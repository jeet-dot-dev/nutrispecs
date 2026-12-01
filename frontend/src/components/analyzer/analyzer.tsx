"use client";

import { RotateCcw } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { NutritionPanel, PredictionPanel } from "@/components/analyzer/analysis-panels";
import { BackendStatus } from "@/components/analyzer/backend-status";
import { ImageUpload, type ImageSelection } from "@/components/analyzer/image-upload";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useApiResource, type Submission } from "@/hooks/use-api-resource";
import { ApiError, calculateNutrition, errorMessage, getFoods, getHealth, predictFood } from "@/lib/api";
import type { NutritionResponse, PredictionResponse } from "@/types/api";

export function Analyzer() {
  const health = useApiResource(getHealth, "The backend status could not be checked.");
  const catalog = useApiResource(getFoods, "The supported food list could not be loaded.");

  const [selection, setSelection] = useState<ImageSelection | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [prediction, setPrediction] = useState<Submission<PredictionResponse>>({ status: "idle" });
  const [foodClass, setFoodClass] = useState("");
  const [confirmedClass, setConfirmedClass] = useState("");
  const [portion, setPortion] = useState("");
  const [portionError, setPortionError] = useState<string | null>(null);
  const [nutrition, setNutrition] = useState<Submission<NutritionResponse>>({ status: "idle" });
  const predictionRequest = useRef<AbortController | null>(null);
  const nutritionRequest = useRef<AbortController | null>(null);

  useEffect(() => () => {
    predictionRequest.current?.abort();
    nutritionRequest.current?.abort();
  }, []);

  const predictions = prediction.status === "ready" && prediction.data.status === "recognized"
    ? prediction.data.top_predictions
    : [];
  const foods = catalog.resource.status === "ready" ? catalog.resource.data.foods : predictions;
  const selectedFood = foods.find((food) => food.class_name === foodClass);
  const isConfirmed = selectedFood !== undefined && confirmedClass === foodClass;
  const started = selection !== null || foodClass !== "" || portion !== "" || uploadError !== null;

  function clearNutrition() {
    nutritionRequest.current?.abort();
    setNutrition({ status: "idle" });
    setPortionError(null);
  }

  function changeImage(next: ImageSelection | null) {
    predictionRequest.current?.abort();
    setSelection(next);
    setUploadError(null);
    setPrediction({ status: "idle" });
    setFoodClass("");
    setConfirmedClass("");
    setPortion("");
    clearNutrition();
  }

  function reset() {
    changeImage(null);
    document.getElementById("upload-title")?.focus();
  }

  function chooseFood(next: string) {
    if (next === foodClass) return;
    setFoodClass(next);
    setConfirmedClass("");
    clearNutrition();
  }

  function changePortion(next: string) {
    if (next === portion) return;
    setPortion(next);
    clearNutrition();
  }

  async function classify() {
    if (!selection || prediction.status === "loading") return;
    predictionRequest.current?.abort();
    const request = new AbortController();
    predictionRequest.current = request;
    setPrediction({ status: "loading" });
    setFoodClass("");
    setConfirmedClass("");
    clearNutrition();

    try {
      const data = await predictFood(selection.file, request.signal);
      if (!request.signal.aborted) {
        setPrediction({ status: "ready", data });
        if (data.status === "recognized") setFoodClass(data.predicted_food.class_name);
      }
    } catch (error) {
      if (!request.signal.aborted) {
        setPrediction({ status: "error", message: errorMessage(error, "The image could not be classified.") });
      }
    }
  }

  async function estimate() {
    if (!isConfirmed || !selectedFood.nutrition_available || nutrition.status === "loading") return;
    const grams = Number(portion);
    if (!Number.isFinite(grams) || grams <= 0) {
      setPortionError("Enter a portion weight greater than 0 g.");
      return;
    }

    nutritionRequest.current?.abort();
    const request = new AbortController();
    nutritionRequest.current = request;
    setPortionError(null);
    setNutrition({ status: "loading" });

    try {
      const data = await calculateNutrition(
        { food_class: selectedFood.class_name, portion_grams: grams },
        request.signal,
      );
      if (!request.signal.aborted) setNutrition({ status: "ready", data });
    } catch (error) {
      if (request.signal.aborted) return;
      const message = errorMessage(error, "The nutrition estimate could not be calculated.");
      if (error instanceof ApiError && error.status === 422) {
        setPortionError(message);
        setNutrition({ status: "idle" });
      } else {
        setNutrition({ status: "error", message });
      }
    }
  }

  return (
    <>
      <div className="analysis-toolbar">
        <BackendStatus health={health.resource} onRetry={() => { health.retry(); catalog.retry(); }} />
        {started && nutrition.status !== "ready" && (
          <Button type="button" variant="ghost" onClick={reset}>
            <RotateCcw aria-hidden /> Reset analysis
          </Button>
        )}
      </div>
      <div className="analyzer-grid">
        <ImageUpload
          selection={selection}
          error={uploadError}
          classifying={prediction.status === "loading"}
          onChange={changeImage}
          onError={setUploadError}
          onClassify={classify}
        />
        <Card className="panel analysis-panel">
          <PredictionPanel
            prediction={prediction}
            catalog={catalog.resource}
            foods={foods}
            foodClass={foodClass}
            selectedFood={selectedFood}
            confirmed={isConfirmed}
            portion={portion}
            portionError={portionError}
            calculating={nutrition.status === "loading"}
            onRetryFoods={catalog.retry}
            onChooseFood={chooseFood}
            onConfirm={() => setConfirmedClass(foodClass)}
            onChangePortion={changePortion}
            onCalculate={estimate}
          />
          <NutritionPanel result={nutrition} onReset={reset} />
        </Card>
      </div>
    </>
  );
}
