import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Game3 from "./components/Game3";

const Home = () => (
  <div className="min-h-screen flex flex-col items-center justify-center text-white bg-gradient-to-br from-purple-900 to-indigo-900">
    <h1 className="text-4xl font-bold mb-6">🚀 AI Story Protocol</h1>
    <a
      href="/game3"
      className="px-8 py-4 rounded-full bg-gradient-to-r from-purple-500 to-pink-600 text-white font-semibold shadow-lg"
    >
      Start Game 3
    </a>
  </div>
);

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route
          path="/game3"
          element={
            <Game3
              onGameFinished={(gameName) => {
                alert(`${gameName} finished!`);
              }}
            />
          }
        />
      </Routes>
    </Router>
  );
}

export default App;
