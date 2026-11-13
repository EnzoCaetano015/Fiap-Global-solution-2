export const apiRoutes = {
  health: "/health",
  catalog: {
    units: "/units",
    unit: (id: string) => `/units/${encodeURIComponent(id)}`,
    indicators: "/indicators",
    metadata: "/catalog/metadata",
    quality: "/catalog/quality",
  },
  recommendations: "/recommendations",
} as const;
