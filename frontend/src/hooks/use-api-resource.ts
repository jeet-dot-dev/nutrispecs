"use client";

import { useEffect, useState } from "react";

import { errorMessage } from "@/lib/api";

export type ApiResource<T> =
  | { status: "loading" }
  | { status: "ready"; data: T }
  | { status: "error"; message: string };

export type Submission<T> = { status: "idle" } | ApiResource<T>;

export function useApiResource<T>(
  load: (signal: AbortSignal) => Promise<T>,
  fallback: string,
) {
  const [attempt, setAttempt] = useState(0);
  const [settled, setSettled] = useState<{ attempt: number; resource: ApiResource<T> }>();

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) {
          setSettled({ attempt, resource: { status: "ready", data } });
        }
      })
      .catch((error: unknown) => {
        if (!controller.signal.aborted) {
          setSettled({ attempt, resource: { status: "error", message: errorMessage(error, fallback) } });
        }
      });
    return () => controller.abort();
  }, [attempt, fallback, load]);

  const resource: ApiResource<T> = settled?.attempt === attempt
    ? settled.resource
    : { status: "loading" };

  return { resource, retry: () => setAttempt((value) => value + 1) };
}
