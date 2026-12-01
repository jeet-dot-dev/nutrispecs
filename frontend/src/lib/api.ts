import type {
  FoodsResponse,
  HealthResponse,
  ModelInfo,
  NutritionRequest,
  NutritionResponse,
  PredictionResponse,
} from "@/types/api";

const baseUrl = (
  process.env.NEXT_PUBLIC_API_BASE_URL?.trim() || "http://localhost:8000/api/v1"
).replace(/\/+$/, "");

export class ApiError extends Error {
  constructor(message: string, public readonly status?: number, options?: ErrorOptions) {
    super(message, options);
    this.name = "ApiError";
  }
}

export function errorMessage(error: unknown, fallback: string): string {
  return error instanceof ApiError ? error.message : fallback;
}

async function responseError(response: Response): Promise<string> {
  const fallback = `The NutriSpecs API returned HTTP ${response.status}. Try again.`;
  if (!response.headers.get("content-type")?.includes("application/json")) return fallback;

  try {
    const body: { detail?: unknown } | null = await response.json();
    if (typeof body?.detail === "string" && body.detail) return body.detail;
    if (Array.isArray(body?.detail)) {
      const message: unknown = body.detail[0]?.msg;
      if (typeof message === "string" && message) return message;
    }
  } catch {
    // Proxies may return an HTTP error without a readable JSON body.
  }
  return fallback;
}

/** Let fetch set the multipart boundary when body is FormData. */
async function requestJson<T>(
  path: `/${string}`,
  options: RequestInit & { timeoutMs?: number } = {},
): Promise<T> {
  const { signal, timeoutMs = 30_000, ...request } = options;
  const headers = new Headers(request.headers);
  headers.set("Accept", "application/json");
  const controller = new AbortController();
  const cancel = () => controller.abort();
  if (signal?.aborted) cancel();
  else signal?.addEventListener("abort", cancel, { once: true });

  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    cancel();
  }, timeoutMs);
  const timeoutError = () => new ApiError("The backend took too long to respond. Try again.");

  try {
    let response: Response;
    try {
      response = await fetch(`${baseUrl}${path}`, {
        ...request,
        headers,
        signal: controller.signal,
        cache: "no-store",
      });
    } catch (cause) {
      if (timedOut) throw timeoutError();
      throw new ApiError(
        "Could not reach the NutriSpecs API. Check that the backend is running and try again.",
        undefined,
        { cause },
      );
    }

    if (!response.ok) {
      const message = await responseError(response);
      if (timedOut) throw timeoutError();
      throw new ApiError(message, response.status);
    }

    try {
      return await response.json() as T;
    } catch (cause) {
      if (timedOut) throw timeoutError();
      throw new ApiError("The NutriSpecs API returned an unreadable response.", response.status, { cause });
    }
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", cancel);
  }
}

export async function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  const data = await requestJson<HealthResponse | null>("/health", { signal, timeoutMs: 6_000 });
  if (
    (data?.status !== "healthy" && data?.status !== "degraded") ||
    typeof data.version !== "string" ||
    typeof data.database?.connected !== "boolean" ||
    typeof data.database.nutrition_data_ready !== "boolean" ||
    typeof data.model?.artifact_available !== "boolean" ||
    typeof data.model.loaded !== "boolean"
  ) {
    throw new ApiError("The NutriSpecs API returned an unexpected health response.");
  }
  return data;
}

export function getFoods(signal?: AbortSignal): Promise<FoodsResponse> {
  return requestJson("/foods", { signal, timeoutMs: 8_000 });
}

export function getModelInfo(signal?: AbortSignal): Promise<ModelInfo> {
  return requestJson("/model/info", { signal, timeoutMs: 8_000 });
}

export function predictFood(file: File, signal?: AbortSignal): Promise<PredictionResponse> {
  const request = new FormData();
  request.set("file", file);
  return requestJson("/predict", { method: "POST", body: request, signal });
}

export function calculateNutrition(
  payload: NutritionRequest,
  signal?: AbortSignal,
): Promise<NutritionResponse> {
  return requestJson("/nutrition", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    signal,
    timeoutMs: 12_000,
  });
}
