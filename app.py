import sqlite3
from flask import Flask, request, redirect, url_for, render_template, g

app = Flask(__name__)

DATABASE = "pokedex.db"


# ---------- Database helpers ----------

def get_db():
    """Get a connection to the SQLite DB for this request."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    """Close DB connection after request ends."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables if they don't exist."""
    schema = """
    CREATE TABLE IF NOT EXISTS Trainers (
        trainer_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT NOT NULL,
        region          TEXT
    );

    CREATE TABLE IF NOT EXISTS Species (
        species_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        pokedex_number  INTEGER NOT NULL UNIQUE,
        name            TEXT NOT NULL,
        primary_type    TEXT NOT NULL,
        secondary_type  TEXT
    );

    CREATE TABLE IF NOT EXISTS Locations (
        location_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Natures (
        nature_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS CapturedPokemon (
        capture_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        nickname        TEXT,
        level           INTEGER NOT NULL,
        nature          TEXT,
        capture_date    TEXT NOT NULL,
        trainer_id      INTEGER NOT NULL,
        species_id      INTEGER NOT NULL,
        location_id     INTEGER,
        notes           TEXT,
        FOREIGN KEY (trainer_id) REFERENCES Trainers(trainer_id),
        FOREIGN KEY (species_id) REFERENCES Species(species_id),
        FOREIGN KEY (location_id) REFERENCES Locations(location_id)


    );

        CREATE TABLE IF NOT EXISTS AuditLog (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        action      TEXT NOT NULL,
        capture_id  INTEGER,
        at          TEXT NOT NULL DEFAULT (datetime('now')),
        details     TEXT
    );
    """

    db = get_db()
    db.executescript(schema)

    # seed some basic data so dropdowns aren't empty
    # (only insert if empty)
    trainer_count = db.execute("SELECT COUNT(*) AS c FROM Trainers").fetchone()["c"]
    if trainer_count == 0:
        db.execute("INSERT INTO Trainers (name, region) VALUES (?, ?)", ("May", "Hoenn"))

    species_count = db.execute("SELECT COUNT(*) AS c FROM Species").fetchone()["c"]
    if species_count == 0:
        db.executemany(
            "INSERT INTO Species (pokedex_number, name, primary_type, secondary_type) VALUES (?, ?, ?, ?)",
            [
                (252, 'Treecko', 'Grass', None),
                (253, 'Grovyle', 'Grass', None),
                (254, 'Sceptile', 'Grass', None),
                (255, 'Torchic', 'Fire', None),
                (256, 'Combusken', 'Fire', 'Fighting'),
                (257, 'Blaziken', 'Fire', 'Fighting'),
                (258, 'Mudkip', 'Water', None),
                (259, 'Marshtomp', 'Water', 'Ground'),
                (260, 'Swampert', 'Water', 'Ground'),
                (261, 'Poochyena', 'Dark', None),
                (262, 'Mightyena', 'Dark', None),
                (263, 'Zigzagoon', 'Normal', None),
                (264, 'Linoone', 'Normal', None),
                (265, 'Wurmple', 'Bug', None),
                (266, 'Silcoon', 'Bug', None),
                (267, 'Beautifly', 'Bug', 'Flying'),
                (268, 'Cascoon', 'Bug', None),
                (269, 'Dustox', 'Bug', 'Poison'),
                (270, 'Lotad', 'Water', 'Grass'),
                (271, 'Lombre', 'Water', 'Grass'),
                (272, 'Ludicolo', 'Water', 'Grass'),
                (273, 'Seedot', 'Grass', None),
                (274, 'Nuzleaf', 'Grass', 'Dark'),
                (275, 'Shiftry', 'Grass', 'Dark'),
                (276, 'Taillow', 'Normal', 'Flying'),
                (277, 'Swellow', 'Normal', 'Flying'),
                (278, 'Wingull', 'Water', 'Flying'),
                (279, 'Pelipper', 'Water', 'Flying'),
                (280, 'Ralts', 'Psychic', 'Fairy'),
                (281, 'Kirlia', 'Psychic', 'Fairy'),
                (282, 'Gardevoir', 'Psychic', 'Fairy'),
                (283, 'Surskit', 'Bug', 'Water'),
                (284, 'Masquerain', 'Bug', 'Flying'),
                (285, 'Shroomish', 'Grass', None),
                (286, 'Breloom', 'Grass', 'Fighting'),
                (287, 'Slakoth', 'Normal', None),
                (288, 'Vigoroth', 'Normal', None),
                (289, 'Slaking', 'Normal', None),
                (290, 'Nincada', 'Bug', 'Ground'),
                (291, 'Ninjask', 'Bug', 'Flying'),
                (292, 'Shedinja', 'Bug', 'Ghost'),
                (293, 'Whismur', 'Normal', None),
                (294, 'Loudred', 'Normal', None),
                (295, 'Exploud', 'Normal', None),
                (296, 'Makuhita', 'Fighting', None),
                (297, 'Hariyama', 'Fighting', None),
                (298, 'Azurill', 'Normal', 'Fairy'),
                (299, 'Nosepass', 'Rock', None),
                (300, 'Skitty', 'Normal', None),
                (301, 'Delcatty', 'Normal', None),
                (302, 'Sableye', 'Dark', 'Ghost'),
                (303, 'Mawile', 'Steel', 'Fairy'),
                (304, 'Aron', 'Steel', 'Rock'),
                (305, 'Lairon', 'Steel', 'Rock'),
                (306, 'Aggron', 'Steel', 'Rock'),
                (307, 'Meditite', 'Fighting', 'Psychic'),
                (308, 'Medicham', 'Fighting', 'Psychic'),
                (309, 'Electrike', 'Electric', None),
                (310, 'Manectric', 'Electric', None),
                (311, 'Plusle', 'Electric', None),
                (312, 'Minun', 'Electric', None),
                (313, 'Volbeat', 'Bug', None),
                (314, 'Illumise', 'Bug', None),
                (315, 'Roselia', 'Grass', 'Poison'),
                (316, 'Gulpin', 'Poison', None),
                (317, 'Swalot', 'Poison', None),
                (318, 'Carvanha', 'Water', 'Dark'),
                (319, 'Sharpedo', 'Water', 'Dark'),
                (320, 'Wailmer', 'Water', None),
                (321, 'Wailord', 'Water', None),
                (322, 'Numel', 'Fire', 'Ground'),
                (323, 'Camerupt', 'Fire', 'Ground'),
                (324, 'Torkoal', 'Fire', None),
                (325, 'Spoink', 'Psychic', None),
                (326, 'Grumpig', 'Psychic', None),
                (327, 'Spinda', 'Normal', None),
                (328, 'Trapinch', 'Ground', None),
                (329, 'Vibrava', 'Ground', 'Dragon'),
                (330, 'Flygon', 'Ground', 'Dragon'),
                (331, 'Cacnea', 'Grass', None),
                (332, 'Cacturne', 'Grass', 'Dark'),
                (333, 'Swablu', 'Normal', 'Flying'),
                (334, 'Altaria', 'Dragon', 'Flying'),
                (335, 'Zangoose', 'Normal', None),
                (336, 'Seviper', 'Poison', None),
                (337, 'Lunatone', 'Rock', 'Psychic'),
                (338, 'Solrock', 'Rock', 'Psychic'),
                (339, 'Barboach', 'Water', 'Ground'),
                (340, 'Whiscash', 'Water', 'Ground'),
                (341, 'Corphish', 'Water', None),
                (342, 'Crawdaunt', 'Water', 'Dark'),
                (343, 'Baltoy', 'Ground', 'Psychic'),
                (344, 'Claydol', 'Ground', 'Psychic'),
                (345, 'Lileep', 'Rock', 'Grass'),
                (346, 'Cradily', 'Rock', 'Grass'),
                (347, 'Anorith', 'Rock', 'Bug'),
                (348, 'Armaldo', 'Rock', 'Bug'),
                (349, 'Feebas', 'Water', None),
                (350, 'Milotic', 'Water', None),
                (351, 'Castform', 'Normal', None),
                (352, 'Kecleon', 'Normal', None),
                (353, 'Shuppet', 'Ghost', None),
                (354, 'Banette', 'Ghost', None),
                (355, 'Duskull', 'Ghost', None),
                (356, 'Dusclops', 'Ghost', None),
                (357, 'Tropius', 'Grass', 'Flying'),
                (358, 'Chimecho', 'Psychic', None),
                (359, 'Absol', 'Dark', None),
                (360, 'Wynaut', 'Psychic', None),
                (361, 'Snorunt', 'Ice', None),
                (362, 'Glalie', 'Ice', None),
                (363, 'Spheal', 'Ice', 'Water'),
                (364, 'Sealeo', 'Ice', 'Water'),
                (365, 'Walrein', 'Ice', 'Water'),
                (366, 'Clamperl', 'Water', None),
                (367, 'Huntail', 'Water', None),
                (368, 'Gorebyss', 'Water', None),
                (369, 'Relicanth', 'Water', 'Rock'),
                (370, 'Luvdisc', 'Water', None),
                (371, 'Bagon', 'Dragon', None),
                (372, 'Shelgon', 'Dragon', None),
                (373, 'Salamence', 'Dragon', 'Flying'),
                (374, 'Beldum', 'Steel', 'Psychic'),
                (375, 'Metang', 'Steel', 'Psychic'),
                (376, 'Metagross', 'Steel', 'Psychic'),
                (377, 'Regirock', 'Rock', None),
                (378, 'Regice', 'Ice', None),
                (379, 'Registeel', 'Steel', None),
                (380, 'Latias', 'Dragon', 'Psychic'),
                (381, 'Latios', 'Dragon', 'Psychic'),
                (382, 'Kyogre', 'Water', None),
                (383, 'Groudon', 'Ground', None),
                (384, 'Rayquaza', 'Dragon', 'Flying'),
                (385, 'Jirachi', 'Steel', 'Psychic'),
                (386, 'Deoxys', 'Psychic', None),
            ],
        )

    nature_count = db.execute("SELECT COUNT(*) AS c FROM Natures").fetchone()["c"]
    if nature_count == 0:
        db.executemany(
            "INSERT INTO Natures (name) VALUES (?)",
            [
                ("Adamant",),
                ("Bashful",),
                ("Bold",),
                ("Brave",),
                ("Calm",),
                ("Careful",),
                ("Docile",),
                ("Gentle",),
                ("Hardy",),
                ("Hasty",),
                ("Impish",),
                ("Jolly",),
                ("Lax",),
                ("Lonely",),
                ("Mild",),
                ("Modest",),
                ("Naive",),
                ("Naughty",),
                ("Quiet",),
                ("Quirky",),
                ("Rash",),
                ("Relaxed",),
                ("Sassy",),
                ("Serious",),
                ("Timid",),
            ],
        )

    location_count = db.execute("SELECT COUNT(*) AS c FROM Locations").fetchone()["c"]
    if location_count == 0:
        db.executemany(
            "INSERT INTO Locations (name) VALUES (?)",
            [

                ("Littleroot Town",),
                ("Oldale Town",),
                ("Petalburg City",),
                ("Rustboro City",),
                ("Dewford Town",),
                ("Slateport City",),
                ("Mauville City",),
                ("Verdanturf Town",),
                ("Fallarbor Town",),
                ("Lavaridge Town",),
                ("Fortree City",),
                ("Lilycove City",),
                ("Mossdeep City",),
                ("Sootopolis City",),
                ("Pacifidlog Town",),
                ("Ever Grande City",),
                ("Route 101",),
                ("Route 102",),
                ("Route 103",),
                ("Route 104",),
                ("Route 105",),
                ("Route 106",),
                ("Route 107",),
                ("Route 108",),
                ("Route 109",),
                ("Route 110",),
                ("Route 111",),
                ("Route 112",),
                ("Route 113",),
                ("Route 114",),
                ("Route 115",),
                ("Route 116",),
                ("Route 117",),
                ("Route 118",),
                ("Route 119",),
                ("Route 120",),
                ("Route 121",),
                ("Route 122",),
                ("Route 123",),
                ("Route 124",),
                ("Route 125",),
                ("Route 126",),
                ("Route 127",),
                ("Route 128",),
                ("Route 129",),
                ("Route 130",),
                ("Route 131",),
                ("Route 132",),
                ("Route 133",),
                ("Route 134",),
                ("Petalburg Woods",),
                ("Rusturf Tunnel",),
                ("Granite Cave",),
                ("Meteor Falls",),
                ("Fiery Path",),
                ("Jagged Pass",),
                ("Mt. Chimney",),
                ("Mt. Pyre",),
                ("Shoal Cave",),
                ("Seafloor Cavern",),
                ("Cave of Origin",),
                ("Victory Road",),
                ("Sky Pillar",),
                ("New Mauville",),
                ("Abandoned Ship",),
                ("Desert Ruins",),
                ("Island Cave",),
                ("Ancient Tomb",),
                ("Sealed Chamber",),
                ("Scorched Slab",),
                ("Safari Zone",),
                ("Mirage Island",),
                ("Southern Island",),
                ("Battle Tower",),
                ("Battle Frontier",),
                ("Desert Underpass",),
                ("Artisan Cave",),
                ("Marine Cave",),
                ("Terra Cave",),
                ("Team Aqua Hideout",),
                ("Team Magma Hideout",),
                ("Weather Institute",),
                ("Devon Corporation",),
                ("Space Center",),
                ("Sootopolis Gym",),
                ("Pokémon League",),
            ],
        )

    db.executescript("""
    -- Species: filter by primary_type in /report
    CREATE INDEX IF NOT EXISTS idx_species_primary_type
        ON Species(primary_type);

    -- Species: lookups / ordering by pokedex_number (dropdown, display)
    CREATE INDEX IF NOT EXISTS idx_species_pokedex
        ON Species(pokedex_number);

    -- CapturedPokemon: joins & filters in /captures and /report
    CREATE INDEX IF NOT EXISTS idx_cp_species
        ON CapturedPokemon(species_id);

    CREATE INDEX IF NOT EXISTS idx_cp_trainer
        ON CapturedPokemon(trainer_id);

    CREATE INDEX IF NOT EXISTS idx_cp_location
        ON CapturedPokemon(location_id);

    -- CapturedPokemon: filters in /report
    CREATE INDEX IF NOT EXISTS idx_cp_level
        ON CapturedPokemon(level);

    CREATE INDEX IF NOT EXISTS idx_cp_capture_date
        ON CapturedPokemon(capture_date);
    """)

    db.commit()


@app.route("/initdb")
def initdb_route():
    """Hit this once in browser to create tables + seed data."""
    init_db()
    return "Database initialized."


# ---------- Requirement 1: CRUD for captured Pokémon ----------

@app.route("/")
def home():
    # simple redirect to list captured mons
    return redirect(url_for("list_captures"))


@app.route("/captures")
def list_captures():
    db = get_db()
    rows = db.execute("""
        SELECT cp.capture_id,
               cp.nickname,
               cp.level,
               cp.capture_date,
               cp.nature,
               cp.notes,
               s.name AS species_name,
               s.pokedex_number,
               s.primary_type,
               s.secondary_type,
               l.name AS location_name,
               t.name AS trainer_name
        FROM CapturedPokemon cp
        JOIN Species s   ON cp.species_id = s.species_id
        LEFT JOIN Locations l ON cp.location_id = l.location_id
        JOIN Trainers t  ON cp.trainer_id = t.trainer_id
        ORDER BY cp.capture_id DESC;
    """).fetchall()
    return render_template("captures_list.html", captures=rows)


@app.route("/captures/new", methods=["GET", "POST"])
def new_capture():
    """Add a newly caught Pokémon (INSERT)."""
    db = get_db()

    if request.method == "POST":
        nickname = request.form.get("nickname") or None
        level = request.form.get("level")
        nature = request.form.get("nature") or None
        capture_date = request.form.get("capture_date")
        trainer_id = request.form.get("trainer_id")
        species_id = request.form.get("species_id")
        location_id = request.form.get("location_id") or None
        notes = request.form.get("notes") or None

        try:
            # explicit transaction for Stage 3
            db.execute("BEGIN IMMEDIATE")
            cur = db.execute("""
                INSERT INTO CapturedPokemon
                  (nickname, level, nature, capture_date,
                   trainer_id, species_id, location_id, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (nickname, level, nature, capture_date,
                  trainer_id, species_id, location_id, notes))
            new_id = cur.lastrowid

            db.execute("""
                INSERT INTO AuditLog (action, capture_id, details)
                VALUES (?, ?, ?)
            """, ("CREATE", new_id,
                  f"species_id={species_id}, level={level}, location_id={location_id}"))

            db.commit()
        except Exception:
            db.rollback()
            raise

        return redirect(url_for("list_captures"))

    # GET: show form
    trainers = db.execute("SELECT trainer_id, name FROM Trainers").fetchall()
    species = db.execute("SELECT species_id, name, pokedex_number FROM Species ORDER BY pokedex_number").fetchall()
    locations = db.execute("SELECT location_id, name FROM Locations ORDER BY name").fetchall()
    natures = db.execute("SELECT name FROM Natures ORDER BY name").fetchall()

    return render_template("capture_form.html",
                           mode="new",
                           trainers=trainers,
                           species=species,
                           locations=locations,
                           natures=natures,
                           capture=None)


@app.route("/captures/<int:capture_id>/edit", methods=["GET", "POST"])
def edit_capture(capture_id):
    """Edit an existing Pokémon entry (UPDATE)."""
    db = get_db()

    if request.method == "POST":
        nickname = request.form.get("nickname") or None
        level = request.form.get("level")
        nature = request.form.get("nature") or None
        capture_date = request.form.get("capture_date")
        trainer_id = request.form.get("trainer_id")
        species_id = request.form.get("species_id")
        location_id = request.form.get("location_id") or None
        notes = request.form.get("notes") or None

        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""
                UPDATE CapturedPokemon
                SET nickname = ?, level = ?, nature = ?, capture_date = ?,
                    trainer_id = ?, species_id = ?, location_id = ?, notes = ?
                WHERE capture_id = ?
            """, (nickname, level, nature, capture_date,
                  trainer_id, species_id, location_id, notes, capture_id))

            db.execute("""
                INSERT INTO AuditLog (action, capture_id, details)
                VALUES (?, ?, ?)
            """, ("UPDATE", capture_id,
                  f"level={level}, nature={nature}, location_id={location_id}"))

            db.commit()
        except Exception:
            db.rollback()
            raise

        return redirect(url_for("list_captures"))

    # GET: load the row + dropdown data
    capture = db.execute("""
        SELECT *
        FROM CapturedPokemon
        WHERE capture_id = ?
    """, (capture_id,)).fetchone()

    trainers = db.execute("SELECT trainer_id, name FROM Trainers").fetchall()
    species = db.execute("SELECT species_id, name, pokedex_number FROM Species ORDER BY pokedex_number").fetchall()
    locations = db.execute("SELECT location_id, name FROM Locations ORDER BY name").fetchall()
    natures = db.execute("SELECT name FROM Natures ORDER BY name").fetchall()

    return render_template("capture_form.html",
                           mode="edit",
                           trainers=trainers,
                           species=species,
                           locations=locations,
                           natures=natures,
                           capture=capture)


@app.route("/captures/<int:capture_id>/delete", methods=["POST"])
def delete_capture(capture_id):
    """Release a Pokémon (DELETE)."""
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM CapturedPokemon WHERE capture_id = ?", (capture_id,))
        db.execute("""
            INSERT INTO AuditLog (action, capture_id, details)
            VALUES (?, ?, ?)
        """, ("DELETE", capture_id, None))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return redirect(url_for("list_captures"))


# ---------- Requirement 2: Report with filters/statistics ----------

@app.route("/report", methods=["GET"])
def report():
    """
    Filter captured Pokémon by type, level range, location, date range.
    Show results + summary stats (avg level, count, unique species).
    This is what you'll show 'before and after' a change in the demo.
    """

    db = get_db()

    # get filter inputs from query params
    selected_type = request.args.get("primary_type") or None
    min_level = request.args.get("min_level") or None
    max_level = request.args.get("max_level") or None
    location_id = request.args.get("location_id") or None
    start_date = request.args.get("start_date") or None
    end_date = request.args.get("end_date") or None

    # build query with optional filters
    base_query = """
        SELECT cp.capture_id,
               cp.nickname,
               cp.level,
               cp.capture_date,
               s.name AS species_name,
               s.primary_type,
               l.name AS location_name
        FROM CapturedPokemon cp
        JOIN Species s ON cp.species_id = s.species_id
        LEFT JOIN Locations l ON cp.location_id = l.location_id
        WHERE 1=1
    """

    params = []

    if selected_type:
        base_query += " AND s.primary_type = ?"
        params.append(selected_type)

    if min_level:
        base_query += " AND cp.level >= ?"
        params.append(min_level)

    if max_level:
        base_query += " AND cp.level <= ?"
        params.append(max_level)

    if location_id:
        base_query += " AND cp.location_id = ?"
        params.append(location_id)

    if start_date:
        base_query += " AND cp.capture_date >= ?"
        params.append(start_date)

    if end_date:
        base_query += " AND cp.capture_date <= ?"
        params.append(end_date)

    base_query += " ORDER BY cp.level DESC;"

    rows = db.execute(base_query, params).fetchall()

    # summary stats: count, avg level, unique species count
    if rows:
        levels = [r["level"] for r in rows]
        avg_level = sum(levels) / len(levels)

        species_seen = {r["species_name"] for r in rows}
        unique_species = len(species_seen)

        total_count = len(rows)
    else:
        avg_level = 0
        unique_species = 0
        total_count = 0

    # for dropdowns in the filter form: types and locations come from DB, NOT hardcoded
    types = db.execute("SELECT DISTINCT primary_type FROM Species ORDER BY primary_type").fetchall()
    locations = db.execute("SELECT location_id, name FROM Locations ORDER BY name").fetchall()

    return render_template(
        "report.html",
        rows=rows,
        avg_level=avg_level,
        unique_species=unique_species,
        total_count=total_count,
        types=types,
        locations=locations,
        # so you can keep filters "sticky" in the UI
        selected_type=selected_type,
        min_level=min_level,
        max_level=max_level,
        location_id=location_id,
        start_date=start_date,
        end_date=end_date
    )


if __name__ == "__main__":
    app.run(debug=True)