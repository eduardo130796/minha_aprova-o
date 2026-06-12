import {

  BrowserRouter,

  Routes,

  Route,

} from "react-router-dom";

import AppLayout from "@/components/layout/AppLayout";

import Mission from "@/pages/Mission";

import Focus from "@/pages/Focus";

import Edital from "@/pages/Edital";

import Progress from "@/pages/Progress";

function App() {

  return (

    <BrowserRouter>

      <Routes>

        <Route
          element={<AppLayout />}
        >

          <Route
            path="/"
            element={<Mission />}
          />

          <Route
            path="/mission"
            element={<Mission />}
          />

          <Route
            path="/focus"
            element={<Focus />}
          />

          <Route
            path="/edital"
            element={<Edital />}
          />

          <Route
            path="/progress"
            element={<Progress />}
          />

        </Route>

      </Routes>

    </BrowserRouter>
  );
}

export default App;