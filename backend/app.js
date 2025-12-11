const map = L.map('map').setView([1.3521, 103.8198], 12);
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png').addTo(map);
const layer = L.layerGroup().addTo(map);

// Clock
setInterval(() => document.getElementById('clock').textContent = new Date().toLocaleTimeString(), 1000);

// Auto Location
function getLocation() {
  navigator.geolocation.getCurrentPosition(p => {
    const la = p.coords.latitude.toFixed(6);
    const lo = p.coords.longitude.toFixed(6);
    document.getElementById('lat').textContent = la;
    document.getElementById('lon').textContent = lo;
    map.setView([la, lo], 16);
  }, () => alert('Location denied'));
}
getLocation();

// Radius
document.getElementById('radius').oninput = e => document.getElementById('radiusVal').textContent = e.target.value;

// Media Preview
document.getElementById('media').onchange = e => {
  const p = document.getElementById('preview');
  p.innerHTML = '';
  for (let f of e.target.files) {
    const el = document.createElement(f.type.startsWith('image') ? 'img' : 'video');
    el.src = URL.createObjectURL(f);
    el.className = 'preview-item';
    if (f.type.startsWith('video')) el.controls = true;
    p.appendChild(el);
  }
};

// Submit
document.getElementById('reportForm').onsubmit = async e => {
  e.preventDefault();
  const f = new FormData();
  f.append('type', document.getElementById('type').value);
  f.append('description', document.getElementById('desc').value);
  f.append('lat', document.getElementById('lat').textContent);
  f.append('lon', document.getElementById('lon').textContent);
  f.append('radius_km', document.getElementById('radius').value);
  for (let file of document.getElementById('media').files) f.append('media', file);

  try {
    await axios.post('http://127.0.0.1:8000/api/v1/incidents/report', f, {headers:{'Content-Type':undefined}});
    alert('REPORT SENT TO SCDF!');
    e.target.reset();
    document.getElementById('preview').innerHTML = '';
  } catch (err) {
    alert('Error: ' + (err.response?.data?.detail || err.message));
  }
};

// Refresh
async function refresh() {
  try {
    const [h,i] = await Promise.all([
      axios.get('http://127.0.0.1:8000/api/v1/analytics/heatmap'),
      axios.get('http://127.0.0.1:8000/api/v1/incidents')
    ]);
    document.getElementById('total').textContent = i.data.items.length;
    document.getElementById('clusters').textContent = h.data.clusters.length;
    document.getElementById('dispatched').textContent = i.data.items.filter(x=>x.responder_id).length;

    layer.clearLayers();
    h.data.clusters.forEach(c => L.circle([c.center[0],c.center[1]], {radius:(c.radius_km||1)*1000, color:'#ef4444', fillOpacity:0.4}).addTo(layer));
    i.data.items.forEach(inc => {
      if (!inc.lat) return;
      const color = inc.responder_id ? '#22c55e' : '#ef4444';
      L.marker([inc.lat, inc.lon], {icon: L.divIcon({html:`<div style="background:${color};width:32px;height:32px;border-radius:50%;border:5px solid white;box-shadow:0 0 30px ${color};"></div>`, iconSize:[32,32]})})
       .addTo(layer);
    });
  } catch(e) {}
}
refresh();
setInterval(refresh, 4000);

document.body.classList.add('loaded');
