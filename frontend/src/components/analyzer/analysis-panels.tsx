import { Check, ChevronDown, LoaderCircle, ScanLine } from "lucide-react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Separator } from "@/components/ui/separator";
import type { ApiResource, Submission } from "@/hooks/use-api-resource";
import type {
  FoodCategory,
  FoodsResponse,
  NutritionResponse,
  PredictionResponse,
} from "@/types/api";

const portionChoices = [50, 100, 150, 200];
const scores = new Intl.NumberFormat("en", { style: "percent", maximumFractionDigits: 2 });
const amounts = new Intl.NumberFormat("en", { maximumFractionDigits: 2 });
const weights = new Intl.NumberFormat("en", { maximumSignificantDigits: 16 });
const nutrients = [
  { field: "calories_kcal", name: "Calories", unit: "kcal" },
  { field: "protein_g", name: "Protein", unit: "g" },
  { field: "carbohydrates_g", name: "Carbohydrates", unit: "g" },
  { field: "fat_g", name: "Fat", unit: "g" },
  { field: "fiber_g", name: "Fibre", unit: "g" },
] as const;

interface PredictionPanelProps {
  prediction: Submission<PredictionResponse>;
  catalog: ApiResource<FoodsResponse>;
  foods: FoodCategory[];
  foodClass: string;
  selectedFood?: FoodCategory;
  confirmed: boolean;
  portion: string;
  portionError: string | null;
  calculating: boolean;
  onRetryFoods: () => void;
  onChooseFood: (name: string) => void;
  onConfirm: () => void;
  onChangePortion: (value: string) => void;
  onCalculate: () => void;
}

export function PredictionPanel({
  prediction,
  catalog,
  foods,
  foodClass,
  selectedFood,
  confirmed,
  portion,
  portionError,
  calculating,
  onRetryFoods,
  onChooseFood,
  onConfirm,
  onChangePortion,
  onCalculate,
}: PredictionPanelProps) {
  const classifying = prediction.status === "loading";

  return (
    <section aria-labelledby="prediction-title">
      <CardHeader>
        <CardTitle><h2 id="prediction-title">Food details</h2></CardTitle>
      </CardHeader>
      <CardContent className="prediction-content">
        {prediction.status === "idle" && (
          <p className="analysis-message">Classify an image for suggestions, or choose a food below.</p>
        )}
        {classifying && (
          <p className="analysis-message inline-status" role="status">
            <LoaderCircle size={16} className="animate-spin" aria-hidden /> Getting predictions…
          </p>
        )}
        {prediction.status === "error" && (
          <Alert variant="destructive">
            <AlertDescription>{prediction.message}</AlertDescription>
          </Alert>
        )}
        {prediction.status === "ready" && prediction.data.status === "uncertain" && (
          <Alert className="stage-alert">
            <ScanLine aria-hidden />
            <AlertDescription>{prediction.data.message}</AlertDescription>
          </Alert>
        )}
        {prediction.status === "ready" && prediction.data.status === "recognized" && (
          <div className="prediction-results">
            <div className="detected-food">
              <span>Detected food</span>
              <strong>{prediction.data.predicted_food.display_name}</strong>
            </div>
            <h3>Top predictions</h3>
            <ol className="prediction-list" aria-label="Food predictions and model confidence">
              {prediction.data.top_predictions.map((item) => (
                <li key={item.class_name}>
                  <Button
                    type="button"
                    variant="outline"
                    className="prediction-option"
                    aria-pressed={item.class_name === foodClass}
                    onClick={() => onChooseFood(item.class_name)}
                  >
                    <span className="prediction-option-label">
                      <span>{item.display_name}</span>
                      <strong>{scores.format(item.confidence)}</strong>
                    </span>
                    <progress className="prediction-score" value={item.confidence} max={1} aria-hidden="true" />
                  </Button>
                </li>
              ))}
            </ol>
            {prediction.data.warning && !confirmed && (
              <Alert className="stage-alert">
                <ScanLine aria-hidden />
                <AlertDescription>{prediction.data.warning}</AlertDescription>
              </Alert>
            )}
          </div>
        )}

        <div className="analysis-field">
          <Label htmlFor="food-category">Food category</Label>
          <div className="food-selection-row">
            <div className="analysis-select">
              <select
                id="food-category"
                value={foodClass}
                disabled={classifying || foods.length === 0}
                onChange={(event) => onChooseFood(event.currentTarget.value)}
              >
                <option value="">
                  {catalog.status === "loading" && foods.length === 0
                    ? "Loading food categories…"
                    : "Choose a food"}
                </option>
                {foods.map((food) => (
                  <option key={food.class_name} value={food.class_name}>
                    {food.display_name}{food.nutrition_available ? "" : " (nutrition unavailable)"}
                  </option>
                ))}
              </select>
              <ChevronDown size={16} aria-hidden />
            </div>
            <Button
              type="button"
              variant="secondary"
              disabled={!selectedFood}
              aria-disabled={confirmed || undefined}
              onClick={confirmed ? undefined : onConfirm}
            >
              {confirmed && <Check aria-hidden />}
              {confirmed ? "Food confirmed" : "Confirm food"}
            </Button>
          </div>
          {catalog.status === "error" && (
            <div className="catalog-error">
              <p className="analysis-message" role="status">The full food list is unavailable. {catalog.message}</p>
              <Button type="button" variant="outline" onClick={onRetryFoods}>Retry food list</Button>
            </div>
          )}
          {selectedFood && !selectedFood.nutrition_available && (
            <p className="analysis-message" role="status">Nutrition information for this food is unavailable.</p>
          )}
        </div>

        <Separator />

        <form
          className="portion-form analysis-field"
          noValidate
          onSubmit={(event) => {
            event.preventDefault();
            onCalculate();
          }}
        >
          <Label htmlFor="portion-size">Portion weight (g)</Label>
          <div className="portion-row">
            <Input
              id="portion-size"
              type="number"
              min="0"
              step="any"
              inputMode="decimal"
              value={portion}
              disabled={!confirmed}
              aria-invalid={Boolean(portionError)}
              aria-describedby={portionError ? "portion-error" : undefined}
              onChange={(event) => onChangePortion(event.currentTarget.value)}
            />
            <div className="portion-options" role="group" aria-label="Quick portion weights">
              {portionChoices.map((grams) => (
                <Button
                  key={grams}
                  type="button"
                  variant="outline"
                  aria-pressed={portion !== "" && Number(portion) === grams}
                  disabled={!confirmed}
                  onClick={() => onChangePortion(String(grams))}
                >
                  {grams} g
                </Button>
              ))}
            </div>
          </div>
          {portionError && <p id="portion-error" className="portion-error" role="alert">{portionError}</p>}
          <Button type="submit" disabled={!confirmed || !selectedFood?.nutrition_available || calculating}>
            {calculating && <LoaderCircle className="animate-spin" aria-hidden />}
            {calculating ? "Calculating…" : "Calculate nutrition"}
          </Button>
        </form>
      </CardContent>
    </section>
  );
}

function NutritionSource({ estimate }: { estimate: NutritionResponse }) {
  // const [publisher, record, url] = estimate.source.split(" | ");
  // const sourceLink = url && /^https?:\/\//i.test(url);

  return (
    <div className="nutrition-source">
      {estimate.source_food_name && (
        <p><strong>Reference recipe</strong> {estimate.source_food_name}</p>
      )}
      {/* <p>
        <strong>Source</strong>{" "}
        {sourceLink ? (
          <a href={url} target="_blank" rel="noreferrer">{publisher} · {record}</a>
        ) : estimate.source}
      </p> */}
      <p>{estimate.disclaimer}</p>
    </div>
  );
}

export function NutritionPanel({
  result,
  onReset,
}: {
  result: Submission<NutritionResponse>;
  onReset: () => void;
}) {
  const estimate = result.status === "ready" ? result.data : null;
  const range = estimate?.calorie_range_kcal;

  return (
    <section className="results-panel" aria-labelledby="nutrition-title">
      <CardHeader>
        <CardTitle><h2 id="nutrition-title">Nutrition estimate</h2></CardTitle>
        <CardDescription role="status">
          {estimate
            ? `${estimate.display_name} · ${weights.format(estimate.portion_grams)} g`
            : result.status === "loading"
              ? "Calculating nutrition for your portion…"
              : "Confirm a food and enter a portion weight to see an estimate."}
        </CardDescription>
      </CardHeader>
      <CardContent className="nutrition-content">
        {result.status === "error" && (
          <Alert variant="destructive">
            <AlertDescription>{result.message}</AlertDescription>
          </Alert>
        )}
        <dl className="nutrient-grid" aria-busy={result.status === "loading"}>
          {nutrients.map(({ field, name, unit }) => {
            const value = estimate?.[field];
            return (
              <div key={field} className="nutrient">
                <dt>{name}</dt>
                <dd>
                  {typeof value === "number" ? <>{amounts.format(value)} <small>{unit}</small></>
                    : estimate ? <span className="nutrient-unavailable">Not available</span>
                    : <><span aria-hidden>—</span><span className="sr-only">Awaiting estimate</span></>}
                </dd>
                {field === "calories_kcal" && range && (
                  <dd className="calorie-range">
                    Recipe range {amounts.format(range.minimum_kcal)}–{amounts.format(range.maximum_kcal)} kcal
                  </dd>
                )}
              </div>
            );
          })}
        </dl>
        {estimate && (
          <>
            <NutritionSource estimate={estimate} />
            <Button type="button" variant="outline" onClick={onReset}>Analyze another food</Button>
          </>
        )}
      </CardContent>
    </section>
  );
}
