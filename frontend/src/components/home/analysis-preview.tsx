"use client";

import { ScanLine } from "lucide-react";
import Image from "next/image";

import { ScanCorners } from "@/components/ui/scan-corners";
import { Skeleton } from "@/components/ui/skeleton";
import { useApiResource } from "@/hooks/use-api-resource";
import { calculateNutrition } from "@/lib/api";

const example = { food_class: "pizza", portion_grams: 150 };
const amount = new Intl.NumberFormat("en", { maximumFractionDigits: 2 });

function getExample(signal: AbortSignal) {
  return calculateNutrition(example, signal);
}

export function AnalysisPreview() {
  const { resource } = useApiResource(getExample, "Example nutrition is temporarily unavailable.");
  const estimate = resource.status === "ready" ? resource.data : null;
  const nutrients = [
    { label: "Calories", unit: "kcal", value: estimate?.calories_kcal },
    { label: "Protein", unit: "g", value: estimate?.protein_g },
    { label: "Carbs", unit: "g", value: estimate?.carbohydrates_g },
    { label: "Fat", unit: "g", value: estimate?.fat_g },
  ];

  return (
    <div className="hero-preview panel app-frame" data-visual aria-label="Nutrition analysis example">
      <div className="preview-header">
        <ScanLine size={18} aria-hidden />
        <span>Example analysis</span>
      </div>
      <div className="hero-preview-photo">
        <Image
          src="/images/pizza-analysis.webp"
          alt="Margherita pizza with mozzarella and basil"
          fill
          preload
          unoptimized
        />
        <ScanCorners />
      </div>
      <div className="preview-body">
        <div className="preview-food">
          <strong>{estimate?.source_food_name ?? "Cheese pizza"}</strong>
          <span>{example.portion_grams} g portion</span>
        </div>
        {resource.status === "error" ? (
          <p className="analysis-message" role="status">Example nutrition is temporarily unavailable.</p>
        ) : (
          <dl className="preview-nutrients" aria-busy={resource.status === "loading"}>
            {nutrients.map(({ label, unit, value }) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>
                  {resource.status === "loading" ? <Skeleton className="preview-placeholder" />
                    : value == null ? "Not available" : <>{amount.format(value)} <small>{unit}</small></>}
                </dd>
              </div>
            ))}
          </dl>
        )}
      </div>
    </div>
  );
}
