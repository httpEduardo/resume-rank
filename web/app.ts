const resultsList = document.getElementById("results") as HTMLUListElement;
const rankButton = document.getElementById("rankButton") as HTMLButtonElement;
const seedButton = document.getElementById("seedButton") as HTMLButtonElement;

type Match = { name: string; score: number };

function renderResults(results: Match[]): void {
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
  const jobText = (document.getElementById("jobInput") as HTMLTextAreaElement).value;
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
