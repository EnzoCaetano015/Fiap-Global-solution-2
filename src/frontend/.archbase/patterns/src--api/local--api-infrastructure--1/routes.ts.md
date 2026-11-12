```typescript
export const apiRoutes = {
  health: "/health",
  catalog: {
    units: "/units",
    unit: (id: string) => `/units/${encodeURIComponent(id)}`,
    indicators: "/indicators",
  },
  recommendations: "/recommendations",
} as const;
```
