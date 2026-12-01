# NutriSpecs

NutriSpecs is a college machine learning project for food recognition and portion-based nutrition estimates. A custom CNN classifies one dominant food item per photo. The user confirms the food category and supplies the portion weight in grams.

**NutriSpecs V1 connects the Next.js analyzer to the local FastAPI backend.** The analyzer previews images, shows ranked model predictions, and calculates nutrition for the confirmed category. The About page reads the exported training results from the API.

## Run the backend

Use Python 3.11. From the repository root, create and activate the virtual environment.

**Windows PowerShell**

```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
```

**macOS and Linux**

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
cp .env.example .env
```

Copy the environment template when setting up a new local environment. On Linux and Windows, install the matching CPU wheels first. [PyTorch installation instructions](https://pytorch.org/get-started/previous-versions/)

```bash
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.14.1 torchvision==0.29.1
```

On macOS, the pinned packages below select the native wheels.

```bash
python -m pip install -r requirements.txt -r requirements-ml.txt
```

### Model assets

Copy the unchanged Colab export files to these locations. Retain the original export as a backup.

| Files | Destination under `backend/` |
| --- | --- |
| `food_model.pth`, `class_names.json`, `model_config.json` | `models/` |
| `model.py` | `app/ml/` |
| `training_metrics.json`, `training_curves.png`, `confusion_matrix.png` | `training/results/` |

The original custom `FoodCNN` architecture loads its state dictionary with strict weight checks. The export specifies RGB images at 128 × 128 with bilinear resize and normalization. The exported class order is authoritative. Startup checks that output is finite and has one score per class.

The supervised Colab training run started from randomly initialized weights. Its exported test accuracy was **72.79%**, macro F1 was **0.7208**, best epoch was **23**, and best validation loss was **0.7972667854885722**. The API returns the full-precision exported figures as fractions where applicable. [Training metrics](backend/training/results/training_metrics.json)

### Nutrition setup

Save the original [INDB 2024.11 workbook](https://www.anuvaad.org.in/wp-content/uploads/2020/07/Anuvaad_INDB_2024.11.xlsx) to `backend/data/raw/nutrition_dataset.xlsx`. From `backend/` on macOS or Linux, run `curl` with this filename when downloading the source for the first time. PowerShell users can use `curl.exe` with the same arguments.

```bash
curl --fail --location https://www.anuvaad.org.in/wp-content/uploads/2020/07/Anuvaad_INDB_2024.11.xlsx -o data/raw/nutrition_dataset.xlsx
python -m scripts.prepare_nutrition_data
python -m scripts.seed_database
```

The first script produces `data/processed/nutrition.csv` in model class order. The second verifies that the CSV matches the reviewed sources before importing it into SQLite. Re-running the importer updates matching classes without duplicates. The schema migrates legacy databases while preserving existing rows.

The ten recipes use INDB, Barbeque Nation's menu nutrition table and Prasuma's product label. Calorie and nutrient values are stored per 100 g. The source for the butter naan recipe gives a 120 g serving, which the script normalizes. The mapping report records exact row IDs, recipe selections, and unavailable nutrients. [Source mappings and verification](backend/data/processed/mapping_report.md)

### Start the API

Run this from the repository root or from `backend/`.

```bash
make dev
```

The shortcut uses `backend/.venv` directly. If Make is unavailable, run `python -m uvicorn app.main:app --reload --port 8000` from `backend/` with the virtual environment active.

Configuration lives in `backend/.env.example`. Relative filesystem paths resolve against `backend/`. Process environment variables override `.env`. CPU is the default inference device. For an environment with appropriate CUDA wheels and a GPU, set `INFERENCE_DEVICE=cuda`. Images are limited to 10 MiB and 20 million decoded pixels by default. The default maximum portion is 5,000 g.

Open [Swagger UI](http://localhost:8000/docs) or [ReDoc](http://localhost:8000/redoc).

| Method | Route | Behavior |
| --- | --- | --- |
| GET | `/api/v1/health` | Reports runtime model and database readiness, including missing food records. |
| GET | `/api/v1/foods` | Lists the ten supported classes in their exported order with nutrition availability. |
| GET | `/api/v1/foods/{class_name}` | Returns the per-100 g reference and its source for a supported food. |
| GET | `/api/v1/model/info` | Returns exported model metadata and test-set training results. |
| POST | `/api/v1/predict` | Accepts a JPEG, PNG or WebP in the multipart `file` field. Returns the top three scores or an uncertain response. |
| POST | `/api/v1/nutrition` | Accepts a confirmed class and weight in grams and returns an estimate and its reference record. |

In Swagger, execute `POST /predict` with a food photo, confirm the correct class, and submit that class and its measured portion to `POST /nutrition`. For example, `{"food_class":"samosa","portion_grams":150}` scales the reference nutrients by `1.5`. Changing the portion or confirmed class is a new nutrition request and uses the same local SQLite data.

Prediction uses a minimum softmax score of 65% by default. Set `MIN_CONFIDENCE_THRESHOLD` in `backend/.env` to a number from 0 to 1 to change the cutoff. Scores below the cutoff return `status: "uncertain"` and leave the category blank. You can try another photo or select and confirm a supported food manually. High scores can still occur on non-food images.

A missing or unusable model degrades health and produces HTTP 503 for prediction. Unknown classes and unavailable nutrition records produce HTTP 404 for nutrition. The API returns null for unavailable nutrients and calorie ranges. Each estimate describes a reference recipe. Ingredients and preparation vary, and softmax scores are uncalibrated.

### Validate the backend

With the model exports and runtime installed, run from `backend/`.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
ruff check app scripts tests
```

Automated database and arithmetic tests use temporary SQLite files. The model tests load the actual exported checkpoint.

## Run the frontend

Use Node.js 22 or newer. Start the API with `make dev` in one terminal. In another terminal, copy `frontend/.env.example` to `frontend/.env.local` for first-time setup.

```bash
cd frontend
npm ci
npm run dev
```

Open [NutriSpecs](http://localhost:3000). The browser uses `NEXT_PUBLIC_API_BASE_URL` for model predictions, food categories, nutrition, readiness, and training metrics. Add a changed frontend origin to `CORS_ORIGINS` in the backend environment. For production, configure the API URL before running `npm run build`. Next.js exports the static site to `frontend/out/`.

### Use the analyzer

1. Open **Analyze**, choose or drop a JPEG, PNG or WebP image, then select **Analyze Food**.
2. Review the three model scores and confirm the category. The food dropdown lets you choose any supported category.
3. Enter a measured portion in grams or choose a quick weight, then select **Calculate nutrition**.
4. Read the estimated nutrients, reference recipe and source. Edit the weight and calculate again, or choose **Analyze another food**.

Unavailable nutrient values appear as **Not available**. Calorie ranges appear when the database has both bounds. The current ten reference recipes provide single calorie estimates.

From `frontend/`, run `npm run lint`, `npm run typecheck` and `npm run build`. With Chrome installed and the frontend dev server running, run `npm run test:browser` to verify the uncertain, manual selection and image replacement flows.

## Repository layout

| Path | Contents |
| --- | --- |
| `frontend/` | Next.js App Router, TypeScript, Tailwind CSS and shadcn/ui |
| `backend/app/` | FastAPI, environment settings, SQLite access, local model and nutrition engine |
| `backend/models/` | Colab checkpoint and model metadata |
| `backend/data/` | Original nutrition workbook, reviewed mapping, generated CSV and local database |
| `backend/scripts/` | Reproducible data preparation and SQLite import |
| `backend/training/` | Colab plan and exported training results |
| `backend/tests/` | Model, preprocessing, API, database and portion tests |

[Image classification dataset](https://huggingface.co/datasets/rajistics/indian_food_images) · [Colab training plan](backend/training/README.md)

Homepage food photography by [Max Griss on Unsplash](https://unsplash.com/photos/a-slice-of-pizza-with-cheese-and-basil-on-plate-Si3KnC_ILaw), used under the [Unsplash License](https://unsplash.com/license).
