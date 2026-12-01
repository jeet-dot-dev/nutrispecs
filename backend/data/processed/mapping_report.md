# Phase 3 nutrition mapping

All ten model classes have a source record with a documented weight basis. Each row represents a single recipe or labelled product.

| Model class | Reviewed record | Source ID | Match |
| --- | --- | --- | --- |
| samosa | Vegetable samosa | INDB BFP431 | Recipe variant |
| pizza | Cheese pizza | INDB ASC376 | Recipe variant |
| burger | Vegetable burger | INDB ASC375 | Recipe variant |
| idli | Idli | INDB ASC144 | Exact |
| masala_dosa | Masala dosa | INDB ASC146 | Exact |
| jalebi | Jalebi | Barbeque Nation 498 | Exact |
| fried_rice | Chinese fried rice | INDB ASC129 | Alternative name |
| momos | Mixed Vegetable Momos | Prasuma 101-2-2-1 | Recipe variant |
| butter_naan | Tandoori Butter Naan | Barbeque Nation 853 | Alternative name |
| dhokla | Dhokla | INDB ASC474 | Exact |

INDB 2024.11 uses the workbook columns `energy_kcal`, `protein_g`, `carb_g`, `fat_g` and `fibre_g` for per-100 g values. Its `unit_serving_*` columns use a separate serving basis. The original workbook is saved locally as `backend/data/raw/nutrition_dataset.xlsx` with SHA-256 `c39023890f45b86b7f68578a4f740c5772234402111054c28a7a867d8dda25d9`. The publisher describes INDB as open access. The project retrieves the original file from the publisher. [INDB workbook](https://www.anuvaad.org.in/wp-content/uploads/2020/07/Anuvaad_INDB_2024.11.xlsx) · [INDB methodology](https://www.anuvaad.org.in/methodology/)

The restaurant table reports nutrients per documented portion. Jalebi is already given for 100 g. The preparation script multiplies the butter naan values by `100 / 120` because its source serving weighs 120 g. The Prasuma momo label gives values per 100 g. [Barbeque Nation jalebi row](https://bn.barbequenation.com/sites/default/files/2024-12/BNHL%20NV%20Final.pdf#page=20) · [Barbeque Nation butter naan row](https://bn.barbequenation.com/sites/default/files/2024-12/BNHL%20NV%20Final.pdf#page=36) · [Prasuma product label](https://www.prasuma.com/product/mixed-vegetable-momos-15pcs)

Momo fibre is unavailable. The workbook serving units and the Prasuma label provide no verified serving weight for the mapped records, so those serving fields are null. The imported recipes provide single energy estimates. The alternative Hugging Face dataset's serving basis could not be verified from its dataset card. [Alternative dataset card](https://huggingface.co/datasets/Rohan8005/foods-nutrition-dataset)
