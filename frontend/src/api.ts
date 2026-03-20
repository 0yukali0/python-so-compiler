export interface BuildRequest {
  source: string;
  ref?: string;
  image_name: string;
  tag: string;
  subdir?: string;
}

export interface BuildResponse {
  task_id: string;
  status: string;
}

export async function startBuild(req: BuildRequest): Promise<BuildResponse> {
  const res = await fetch("/api/build", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Build request failed (${res.status}): ${text}`);
  }
  return res.json();
}

export function createLogStream(
  taskId: string,
  onLine: (line: string) => void,
  onDone: (status: string) => void,
  onError: (err: Event) => void
): EventSource {
  const es = new EventSource(`/api/build/${taskId}/logs`);

  es.onmessage = (e) => {
    onLine(e.data);
  };

  es.addEventListener("done", (e) => {
    onDone((e as MessageEvent).data);
    es.close();
  });

  es.onerror = (e) => {
    onError(e);
    es.close();
  };

  return es;
}
