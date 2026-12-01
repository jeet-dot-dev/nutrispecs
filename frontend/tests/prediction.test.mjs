import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import { chromium } from "playwright-core";

const warning = "Unable to recognize a supported food. Please upload a clear food image.";
const baseUrl = process.env.BROWSER_TEST_BASE_URL ?? "http://localhost:3000";
const foods = [
  { class_name: "idli", display_name: "Idli", nutrition_available: true, typical_serving_grams: null },
  { class_name: "samosa", display_name: "Samosa", nutrition_available: true, typical_serving_grams: null },
  { class_name: "dhokla", display_name: "Dhokla", nutrition_available: true, typical_serving_grams: null },
];
const predictions = foods.map(({ class_name, display_name, nutrition_available }, index) => ({
  class_name, display_name, nutrition_available,
  confidence: [0.76, 0.13, 0.07][index],
}));

test("uncertain images require a manual choice and replacing an image clears the estimate", {
  timeout: 30_000,
}, async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(8_000);

    let predictionRequests = 0;
    let estimateRequests = 0;
    await page.route(/\/api\/v1\/(health|foods|predict|nutrition)$/, async (route) => {
      const request = route.request();
      const headers = {
        "access-control-allow-origin": "*",
        "access-control-allow-methods": "GET, POST, OPTIONS",
        "access-control-allow-headers": "Content-Type",
      };
      if (request.method() === "OPTIONS") {
        await route.fulfill({ status: 204, headers });
        return;
      }

      const endpoint = new URL(request.url()).pathname.split("/").at(-1);
      let json;
      switch (endpoint) {
        case "health":
          json = {
            status: "healthy",
            version: "test",
            database: { connected: true, nutrition_data_ready: true },
            model: { artifact_available: true, loaded: true },
          };
          break;
        case "foods":
          json = { total: foods.length, foods };
          break;
        case "predict":
          predictionRequests += 1;
          json = predictionRequests === 1
            ? {
                status: "recognized",
                predicted_food: predictions[0],
                top_predictions: predictions,
                requires_confirmation: true,
                warning: null,
              }
            : {
                status: "uncertain",
                message: warning,
                predicted_food: null,
                top_predictions: [],
                requires_confirmation: true,
              };
          break;
        case "nutrition": {
          estimateRequests += 1;
          const { food_class, portion_grams } = request.postDataJSON();
          json = {
            food_class, portion_grams,
            display_name: foods.find((food) => food.class_name === food_class).display_name,
            calories_kcal: 200,
            protein_g: 5,
            carbohydrates_g: 25,
            fat_g: 3,
            fiber_g: null,
            calorie_range_kcal: null,
            source: "Browser test fixture",
            source_food_name: null,
            recipe_variant: null,
            nutrition_per_100g: {
              calories_per_100g: 200,
              protein_per_100g: 5,
              carbohydrates_per_100g: 25,
              fat_per_100g: 3,
              fiber_per_100g: null,
              calories_min_per_100g: null,
              calories_max_per_100g: null,
            },
            disclaimer: "Estimate for the confirmed portion.",
          };
          break;
        }
        default:
          throw new Error(`Unexpected endpoint: ${endpoint}`);
      }

      await route.fulfill({ json, headers });
    });

    const photo = await readFile(new URL("../public/images/chicken-biryani.webp", import.meta.url));
    const button = (name) => page.getByRole("button", { name, exact: true });
    const category = page.getByRole("combobox", { name: "Food category" });
    const portion = page.getByLabel("Portion weight (g)");
    const results = page.locator(".results-panel");
    const predictionsList = page.getByRole("list", { name: "Food predictions and model confidence" });
    const fileInput = page.getByLabel("Food image file");

    async function selectImage(name) {
      await fileInput.setInputFiles({ name, mimeType: "image/webp", buffer: photo });
      await page.getByAltText("Preview of the selected food image").waitFor();
    }

    await page.goto(new URL("/analyze/", baseUrl).href);
    await page.getByText("Ready to analyze", { exact: true }).waitFor();
    await category.locator('option[value="idli"]').waitFor({ state: "attached" });
    await selectImage("recognized.webp");
    await button("Analyze Food").click();
    await predictionsList.waitFor();
    assert.equal(await predictionsList.getByRole("listitem").count(), 3);
    assert.equal(await category.inputValue(), "idli");
    assert(await portion.isDisabled());
    await button("Confirm food").click();
    await button("100 g").click();
    await button("Calculate nutrition").click();
    await results.getByText("Idli · 100 g", { exact: true }).waitFor();

    await selectImage("uncertain.webp");
    await predictionsList.waitFor({ state: "detached" });
    await results.getByText("Idli · 100 g", { exact: true }).waitFor({ state: "detached" });
    assert.equal(await category.inputValue(), "");
    assert.equal(await portion.inputValue(), "");

    await button("Analyze Food").click();
    await page.getByRole("alert").getByText(warning, { exact: true }).waitFor();
    assert.equal(await category.inputValue(), "");
    assert.equal(await predictionsList.count(), 0);
    assert(await button("Confirm food").isDisabled());
    assert(await portion.isDisabled());
    assert(await button("Calculate nutrition").isDisabled());
    assert.equal(estimateRequests, 1);

    await category.selectOption("samosa");
    assert(await button("Confirm food").isEnabled());
    assert(await portion.isDisabled());
    await button("Confirm food").click();
    await button("150 g").click();
    await button("Calculate nutrition").click();
    await results.getByText("Samosa · 150 g", { exact: true }).waitFor();
    assert.equal(estimateRequests, 2);

    await selectImage("replacement.webp");
    await page.getByText(warning, { exact: true }).waitFor({ state: "detached" });
    await results.getByText("Samosa · 150 g", { exact: true }).waitFor({ state: "detached" });
    assert.equal(await category.inputValue(), "");
    assert(await button("Confirm food").isDisabled());
    assert(await portion.isDisabled());
    assert(await button("Calculate nutrition").isDisabled());
  } finally {
    await browser.close();
  }
});
