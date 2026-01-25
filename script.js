// Backend Search
async function search() {
  const query = document.getElementById("query").value.trim();
  const resultsContainer = document.getElementById("results");
  resultsContainer.innerHTML = "<p>Searching...</p>";
  if(!query) return;

  try {
    const res = await axios.post("http://127.0.0.1:5000/search", { query });
    const data = res.data;

    if(!data || data.length===0){
      resultsContainer.innerHTML = "<p>No results found.</p>";
      return;
    }

    resultsContainer.innerHTML = "";
    data.forEach(item => {
      const card = document.createElement("div");
      card.className = "card";

      // Image
      const img = document.createElement("img");
      img.src = item.image || "https://via.placeholder.com/280x160?text=No+Image";
      card.appendChild(img);

      // Model
      const h3 = document.createElement("h3");
      h3.textContent = item.model;
      card.appendChild(h3);

      // Themes
      const themesDiv = document.createElement("div");
      themesDiv.className = "themes";
      (item.themes||[]).forEach(theme=>{
        const span = document.createElement("span");
        span.className="theme-badge";
        span.textContent=theme;
        themesDiv.appendChild(span);
      });
      card.appendChild(themesDiv);

      // Description
      const desc = document.createElement("div");
      desc.className="description";
      desc.textContent=item.description||"";
      card.appendChild(desc);

      // Substitutes
      const subDiv = document.createElement("div");
      subDiv.className="substitutes";
      subDiv.innerHTML="Substitutes: <span>"+(item.substitutes||[]).join(", ")+"</span>";
      card.appendChild(subDiv);

      resultsContainer.appendChild(card);
    });

  } catch(err){
    console.error(err);
    resultsContainer.innerHTML="<p>Error fetching results.</p>";
  }
}

// Hero fragment animation
const hero = document.querySelector('.hero');
const fragmentContainer = document.querySelector('.hero-fragments');
const rows=5,cols=5;
const fragments=[];

for(let y=0;y<rows;y++){
  for(let x=0;x<cols;x++){
    const frag=document.createElement('div');
    frag.className='hero-fragment';
    frag.style.left=`${x*20}%`;
    frag.style.top=`${y*20}%`;
    frag.style.backgroundPosition=`${x*25}% ${y*25}%`;
    frag.dataset.tx=(Math.random()-0.5)*600;
    frag.dataset.ty=(Math.random()-0.5)*600;
    frag.dataset.rot=(Math.random()-0.5)*90;
    fragmentContainer.appendChild(frag);
    fragments.push(frag);
  }
}

window.addEventListener('scroll',()=>{
  const rect=hero.getBoundingClientRect();
  const progress=Math.min(Math.max(-rect.top/rect.height,0),1);
  fragments.forEach(frag=>{
    const tx=frag.dataset.tx*progress;
    const ty=frag.dataset.ty*progress;
    const rot=frag.dataset.rot*progress;
    frag.style.transform=`translate(${tx}px,${ty}px) rotate(${rot}deg)`;
    frag.style.opacity=1-progress;
  });
});

// Comet streaks
const streakContainer=document.createElement('div');
streakContainer.style.position='absolute';
streakContainer.style.top='0';
streakContainer.style.left='0';
streakContainer.style.width='100%';
streakContainer.style.height='100%';
streakContainer.style.pointerEvents='none';
hero.appendChild(streakContainer);

function spawnComet(){
  const comet=document.createElement('div');
  comet.className='comet-streak';
  const top=Math.random()*hero.offsetHeight;
  const angle=Math.random()*10-5;
  const duration=4+Math.random()*3;
  comet.style.top=`${top}px`;
  comet.style.setProperty('--angle',`${angle}deg`);
  comet.style.animationDuration=`${duration}s`;
  streakContainer.appendChild(comet);
  comet.addEventListener('animationend',()=>comet.remove());
}

let streakInterval;
function startComets(){if(streakInterval)return;streakInterval=setInterval(spawnComet,1000+Math.random()*1000);}
function stopComets(){clearInterval(streakInterval);streakInterval=null;}
window.addEventListener('scroll',()=>{
  if(window.scrollY<100){startComets();}else{stopComets();}
});
if(window.scrollY<100)startComets();