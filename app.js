let cars = [];

fetch("toyota_embeddings.json")
    .then(res => res.json())
    .then(data => cars = data);

// Cosine similarity
function similarity(a, b) {
    let dot = 0, magA = 0, magB = 0;
    for (let i = 0; i < a.length; i++) {
        dot += a[i] * b[i];
        magA += a[i] * a[i];
        magB += b[i] * b[i];
    }
    return dot / (Math.sqrt(magA) * Math.sqrt(magB));
}

// VERY lightweight query embedding
function embedQuery(text) {
    // simple hashing embedding (fast proxy)
    const vec = new Array(384).fill(0);
    for (let i = 0; i < text.length; i++) {
        vec[i % 384] += text.charCodeAt(i) / 255;
    }
    return vec;
}

function searchCars() {
    const query = document.getElementById("query").value;
    const resultsDiv = document.getElementById("results");
    resultsDiv.innerHTML = "";

    const queryVec = embedQuery(query);

    const results = cars
        .map(car => ({
            model: car.model,
            score: similarity(queryVec, car.embedding),
            summary: car.summary
        }))
        .sort((a, b) => b.score - a.score)
        .slice(0, 6);

    results.forEach((car, i) => {
        const div = document.createElement("div");
        div.className = "result " + (i < 3 ? "top" : "other");

        div.innerHTML = `
            <h3>#${i + 1}: ${car.model}</h3>
            <p><strong>Why this matches:</strong></p>
            <p>${car.summary}</p>
        `;

        resultsDiv.appendChild(div);
    });
}