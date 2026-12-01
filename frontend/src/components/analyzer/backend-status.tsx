import { CircleCheck, CircleAlert } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import type { ApiResource } from "@/hooks/use-api-resource";
import type { HealthResponse } from "@/types/api";

export function BackendStatus({
  health,
  onRetry,
}: {
  health: ApiResource<HealthResponse>;
  onRetry: () => void;
}) {
  return (
    <div className="backend-status">
      <div className="backend-status-message" role="status" aria-label="Analysis availability">
        {health.status === "loading" && (
          <Badge variant="secondary">
            <Skeleton className="status-placeholder" /> Checking availability
          </Badge>
        )}
        {health.status === "error" && (
          <span><CircleAlert size={16} aria-hidden /> Analysis service unavailable</span>
        )}
        {health.status === "ready" && (
          <>
            {health.data.status === "healthy" && (
              <Badge variant="secondary"><CircleCheck aria-hidden /> Ready to analyze</Badge>
            )}
            {!health.data.model.loaded && <span>Photo analysis is temporarily unavailable.</span>}
            {!health.data.database.connected && <span>Nutrition estimates are temporarily unavailable.</span>}
            {health.data.database.connected && !health.data.database.nutrition_data_ready && (
              <span>Some foods are missing nutrition data.</span>
            )}
          </>
        )}
      </div>
      {(health.status === "error" || (health.status === "ready" && health.data.status === "degraded")) && (
        <Button type="button" variant="outline" size="sm" onClick={onRetry}>Check again</Button>
      )}
    </div>
  );
}
