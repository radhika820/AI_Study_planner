import React, { useState, useEffect } from "react";
import "./Dashboard.css";

function Dashboard({ plan, onLogout, onGenerate }) {
  const [localPlan, setLocalPlan] = useState(plan);

  useEffect(() => {
    setLocalPlan(plan);
  }, [plan]);

  if (!localPlan) {
    return (
      <div className="dashboard-container">
        <div className="card empty-card">
          <h2>No Active Study Plan</h2>
          <button className="primary-btn" onClick={onGenerate}>
            Generate Plan
          </button>
          <button className="secondary-btn" onClick={onLogout}>
            Logout
          </button>
        </div>
      </div>
    );
  }

  const schedule =
    localPlan.generated_plan || localPlan.plan || [];

  // 🔹 Countdown
  const today = new Date();
  const examDate = new Date(localPlan.exam_date);
  const daysLeft = Math.ceil(
    (examDate - today) / (1000 * 60 * 60 * 24)
  );

  const toggleTopic = async (dayIndex, topicIndex) => {
    console.log("Clicked:", dayIndex, topicIndex);
  const token = localStorage.getItem("token");

  await fetch(
    `http://127.0.0.1:8000/update-topic?day_index=${dayIndex}&topic_index=${topicIndex}`,
    {
      method: "PATCH",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  // Refresh plan from backend
  const response = await fetch(
    "http://127.0.0.1:8000/active-plan",
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  const updatedPlan = await response.json();
  setLocalPlan(updatedPlan);
};

  // 🔹 Progress Calculation
  const allTopics = schedule.flatMap(
    (day) => day.topics || []
  );

  const completedTopics = allTopics.filter(
    (topic) => topic.completed
  ).length;

  const totalTopics = allTopics.length;

  const progress =
    totalTopics > 0
      ? Math.round(
          (completedTopics / totalTopics) * 100
        )
      : 0;

  return (
    <div className="dashboard-container">
      <div className="header">
        <div>
          <h1>📚 Study Dashboard</h1>

          <p className="subject-name">
            Subject: <strong>{localPlan.subject}</strong>
          </p>

          <p className="exam-info">
            Exam Date: {localPlan.exam_date}
          </p>

          <p className="countdown">
            {daysLeft > 0
              ? `⏳ ${daysLeft} Days Left`
              : "⚠️ Exam Day Reached"}
          </p>

          <div className="progress-container">
            <div className="progress-text">
              Progress: {progress}%
            </div>

            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${progress}%` }}
              ></div>
            </div>
          </div>
        </div>

        <div>
          <button className="primary-btn" onClick={onGenerate}>
            + New Plan
          </button>
          <button className="secondary-btn" onClick={onLogout}>
            Logout
          </button>
        </div>
      </div>

      <div className="plan-grid">
        {schedule.map((day, dayIndex) => (
          <div key={dayIndex} className="card">
            <h3 className="date-title">{day.day}</h3>

            <ul>
              {(day.topics || []).map(
                (topic, topicIndex) => (
                  <li
                    key={topicIndex}
                    onClick={() =>
                      toggleTopic(dayIndex, topicIndex)
                    }
                    style={{
                      cursor: "pointer",
                      opacity: topic.completed
                        ? 0.6
                        : 1,
                      textDecoration:
                        topic.completed
                          ? "line-through"
                          : "none",
                    }}
                  >
                    {topic.title}{" "}
                    {topic.completed ? "✅" : ""}
                  </li>
                )
              )}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
}

export default Dashboard;