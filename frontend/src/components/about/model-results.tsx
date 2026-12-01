"use client";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useApiResource } from "@/hooks/use-api-resource";
import { getModelInfo } from "@/lib/api";

const accuracy = new Intl.NumberFormat("en", {
  style: "percent",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

export function ModelResults() {
  const { resource, retry } = useApiResource(getModelInfo, "The model results could not be loaded.");
  const model = resource.status === "ready" ? resource.data : null;
  const metrics = [
    {
      title: "Test accuracy",
      display: model?.test_accuracy == null ? null : accuracy.format(model.test_accuracy),
    },
    {
      title: "Macro F1 score",
      display: model?.macro_f1 == null ? null : model.macro_f1.toFixed(4),
    },
    {
      title: "Supported food categories",
      display: model?.num_classes,
    },
  ];

  return (
    <Card className="panel model-panel" aria-labelledby="model-results-title">
      <CardHeader>
        <CardTitle><h2 id="model-results-title">CNN training results</h2></CardTitle>
        <CardDescription>Evaluation on a held-out test set.</CardDescription>
      </CardHeader>
      <CardContent>
        {resource.status === "error" ? (
          <div className="catalog-error">
            <Alert variant="destructive">
              <AlertDescription>{resource.message}</AlertDescription>
            </Alert>
            <Button type="button" variant="outline" onClick={retry}>Retry model results</Button>
          </div>
        ) : (
          <dl className="model-metrics" aria-busy={resource.status === "loading"}>
            {metrics.map(({ title, display }) => (
              <div key={title} className="model-metric">
                <dt>{title}</dt>
                <dd>{model ? display ?? "Not available" : <Skeleton className="metric-placeholder" />}</dd>
              </div>
            ))}
          </dl>
        )}
      </CardContent>
    </Card>
  );
}
