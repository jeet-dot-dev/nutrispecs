export interface HealthResponse {
  status: "healthy" | "degraded";
  version: string;
  database: {
    connected: boolean;
    food_count: number;
    nutrition_data_ready: boolean;
    missing_classes: string[];
  };
  model: {
    artifact_available: boolean;
    loaded: boolean;
    architecture: string | null;
    device: string | null;
    num_classes: number;
  };
}

export interface FoodCategory {
  class_name: string;
  display_name: string;
  nutrition_available: boolean;
}

export interface FoodSummary extends FoodCategory {
  typical_serving_grams: number | null;
}

export interface FoodsResponse {
  total: number;
  foods: FoodSummary[];
}

export interface FoodPrediction extends FoodCategory {
  confidence: number;
}

export type PredictionResponse =
  | {
      status: "recognized";
      predicted_food: FoodPrediction;
      top_predictions: FoodPrediction[];
      requires_confirmation: true;
      warning: string | null;
    }
  | {
      status: "uncertain";
      message: string;
      predicted_food: null;
      top_predictions: [];
      requires_confirmation: true;
    };

export interface NutritionRequest {
  food_class: string;
  portion_grams: number;
}

export interface NutritionPer100g {
  calories_per_100g: number;
  protein_per_100g: number | null;
  carbohydrates_per_100g: number | null;
  fat_per_100g: number | null;
  fiber_per_100g: number | null;
  calories_min_per_100g: number | null;
  calories_max_per_100g: number | null;
}

export interface NutritionResponse {
  food_class: string;
  display_name: string;
  portion_grams: number;
  calories_kcal: number;
  protein_g: number | null;
  carbohydrates_g: number | null;
  fat_g: number | null;
  fiber_g: number | null;
  calorie_range_kcal: {
    minimum_kcal: number;
    maximum_kcal: number;
  } | null;
  nutrition_per_100g: NutritionPer100g;
  source: string;
  source_food_name: string | null;
  recipe_variant: string | null;
  disclaimer: string;
}

export interface ModelInfo {
  architecture: string;
  num_classes: number;
  class_names: string[];
  image_size: number;
  training_approach: "supervised_custom_cnn_from_scratch";
  pretrained_weights_used: false;
  best_epoch: number | null;
  best_val_loss: number | null;
  test_accuracy: number | null;
  macro_f1: number | null;
}
