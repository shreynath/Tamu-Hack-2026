const fs = require("fs");

// ====== MODELS ======
const MODELS = [
  "GR Supra","GR Corolla","GR86","RAV4","4Runner","Tacoma","Tundra",
  "Highlander","Grand Highlander","Land Cruiser","Camry","Corolla",
  "Crown","Avalon","Prius","Venza","Sienna","Sequoia"
];

// ====== DEALERS ======
const DEALERS = [
  { city:"Austin", state:"TX", lat:30.2672, lon:-97.7431 },
  { city:"Dallas", state:"TX", lat:32.7767, lon:-96.7970 },
  { city:"Houston", state:"TX", lat:29.7604, lon:-95.3698 },
  { city:"Denver", state:"CO", lat:39.7392, lon:-104.9903 },
  { city:"Phoenix", state:"AZ", lat:33.4484, lon:-112.0740 },
  { city:"Los Angeles", state:"CA", lat:34.0522, lon:-118.2437 },
  { city:"San Diego", state:"CA", lat:32.7157, lon:-117.1611 },
  { city:"Chicago", state:"IL", lat:41.8781, lon:-87.6298 },
  { city:"Miami", state:"FL", lat:25.7617, lon:-80.1918 },
  { city:"Atlanta", state:"GA", lat:33.7490, lon:-84.3880 }
];

// ====== PRICE RANGES ======
const PRICE_MAP = {
  "GR Supra":[45000,60000],
  "GR Corolla":[36000,42000],
  "GR86":[29000,35000],
  "RAV4":[28000,42000],
  "4Runner":[40000,52000],
  "Tacoma":[32000,47000],
  "Tundra":[38000,62000],
  "Highlander":[37000,52000],
  "Grand Highlander":[43000,58000],
  "Land Cruiser":[55000,70000],
  "Camry":[27000,36000],
  "Corolla":[23000,30000],
  "Crown":[41000,52000],
  "Avalon":[39000,47000],
  "Prius":[27000,35000],
  "Venza":[38000,48000],
  "Sienna":[36000,50000],
  "Sequoia":[60000,75000]
};

// ====== HELPERS ======
function rand(min, max){
  return Math.floor(Math.random()*(max-min+1))+min;
}

function vin(){
  return Math.random().toString(36).substring(2,10).toUpperCase();
}

// ====== GENERATE ======
const rows = [];
rows.push("vin,model,price,inventory,city,state,lat,lon");

MODELS.forEach(model=>{
  for(let i=0;i<rand(8,20);i++){
    const d = DEALERS[rand(0,DEALERS.length-1)];
    const [min,max] = PRICE_MAP[model];

    rows.push([
      vin(),
      model,
      rand(min,max),
      rand(1,25),
      d.city,
      d.state,
      d.lat,
      d.lon
    ].join(","));
  }
});

// ====== WRITE FILE ======
fs.writeFileSync("toyota_inventory.csv", rows.join("\n"));
console.log("✅ toyota_inventory.csv generated");