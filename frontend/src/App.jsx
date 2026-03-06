import { useState, useEffect } from "react";
import Login from "./components/Login";
import Dashboard from "./components/Dashboard";
import PlanForm from "./components/PlanForm";

function App() {
  const [plan, setPlan] = useState(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token) {
      setIsLoggedIn(true);
      fetchActivePlan(token);
    }
  }, []);

  const fetchActivePlan = async (token) => {
    try {
      const response = await fetch("http://127.0.0.1:8000/active-plan", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();

      if (response.ok) {
        setPlan(data);
      } else {
        setPlan(null);
      }
    } catch (error) {
      console.log("Error fetching plan");
    }
  };

  const handleLogin = (token) => {
    setIsLoggedIn(true);
    fetchActivePlan(token);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    setIsLoggedIn(false);
    setPlan(null);
    setShowForm(false);
  };

  const generateNewPlan = async (
    subject,
    exam_date,
    daily_hours,
    total_topics
  ) => {
    const token = localStorage.getItem("token");

    try {
      const response = await fetch("http://127.0.0.1:8000/generate-plan", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          subject,
          exam_date,
          daily_hours,
          total_topics,
        }),
      });

      if (response.ok) {
        // 🔥 IMPORTANT FIX
        // After generating, fetch the active plan again
        await fetchActivePlan(token);
        setShowForm(false);
      } else {
        console.log("Plan generation failed");
      }
    } catch (error) {
      console.log("Error generating plan");
    }
  };

  return (
    <div style={{ padding: "40px", fontFamily: "Arial" }}>
      {!isLoggedIn ? (
        <Login onLogin={handleLogin} />
      ) : (
        <>
          {showForm && (
            <PlanForm onGenerate={generateNewPlan} />
          )}

          <Dashboard
            plan={plan}
            onLogout={handleLogout}
            onGenerate={() => setShowForm(true)}
          />
        </>
      )}
    </div>
  );
}

export default App;