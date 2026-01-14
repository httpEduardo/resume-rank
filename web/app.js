const resultsList = document.getElementById("results");
const rankButton = document.getElementById("rankButton");
const seedButton = document.getElementById("seedButton");

function renderResults(results) {
  resultsList.innerHTML = "";
  if (!results.length) {
    resultsList.innerHTML = "<li>No matches yet.</li>";
    return;
  }
  results.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.name}: ${item.score}`;
    resultsList.appendChild(li);
  });
}

rankButton.addEventListener("click", () => {
  const jobText = document.getElementById("jobInput").value;
  fetch("/api/rank", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ job_text: jobText, top_k: 3 }),
  })
    .then((res) => res.json())
    .then((data) => renderResults(data.results || []));
});

seedButton.addEventListener("click", () => {
  fetch("/api/seed", { method: "POST" })
    .then((res) => res.json())
    .then(() => alert("Sample resumes loaded."));
});
