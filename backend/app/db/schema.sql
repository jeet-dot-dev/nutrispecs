CREATE TABLE IF NOT EXISTS foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_name TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    calories_per_100g REAL NOT NULL CHECK (calories_per_100g >= 0),
    protein_per_100g REAL CHECK (protein_per_100g >= 0),
    carbohydrates_per_100g REAL CHECK (carbohydrates_per_100g >= 0),
    fat_per_100g REAL CHECK (fat_per_100g >= 0),
    fiber_per_100g REAL CHECK (fiber_per_100g >= 0),
    typical_serving_grams REAL CHECK (typical_serving_grams > 0),
    calories_min_per_100g REAL CHECK (calories_min_per_100g >= 0),
    calories_max_per_100g REAL CHECK (
        (calories_min_per_100g IS NULL AND calories_max_per_100g IS NULL)
        OR (
            calories_min_per_100g IS NOT NULL
            AND calories_max_per_100g IS NOT NULL
            AND calories_per_100g BETWEEN calories_min_per_100g AND calories_max_per_100g
        )
    ),
    source TEXT NOT NULL,
    source_food_name TEXT,
    recipe_variant TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
