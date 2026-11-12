import { createBrowserRouter } from "react-router-dom";
import { AppLayout } from "./layout";
import { pages } from "./pages";
export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      { path: "/", element: <pages.Home /> },
      { path: "/buscar", element: <pages.Search /> },
      { path: "/orientacao", element: <pages.Orientation /> },
      { path: "/unidades/:id", element: <pages.Detail /> },
      { path: "/indicadores", element: <pages.Dashboard /> },
      { path: "*", element: <pages.NotFound /> },
    ],
  },
]);
