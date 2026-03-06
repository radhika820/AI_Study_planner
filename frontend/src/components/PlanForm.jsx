import { useState } from "react";

function PlanForm({ onGenerate }) {
  const [subject, setSubject] = useState("");
  const [examDate, setExamDate] = useState("");
  const [dailyHours, setDailyHours] = useState("");
  const [totalTopics, setTotalTopics] = useState("");

  return (
    <div style={{ marginBottom: "30px" }}>
      <h3>Create New Plan</h3>

      <input placeholder="Subject"
        value={subject}
        onChange={(e) => setSubject(e.target.value)} />

      <br /><br />

      <input type="date"
        value={examDate}
        onChange={(e) => setExamDate(e.target.value)} />

      <br /><br />

      <input type="number" placeholder="Daily Hours"
        value={dailyHours}
        onChange={(e) => setDailyHours(e.target.value)} />

      <br /><br />

      <input type="number" placeholder="Total Topics"
        value={totalTopics}
        onChange={(e) => setTotalTopics(e.target.value)} />

      <br /><br />

      <button
        onClick={() =>
          onGenerate(subject, examDate, Number(dailyHours), Number(totalTopics))
        }
      >
        Generate Plan
      </button>
    </div>
  );
}

export default PlanForm;