// API perus-URL
const API_BASE = '/api/v1';

// Chart.js instanssi
let consumptionChart = null;

// Carlos gallery
let currentCarlos = 1;

// Sivun lataus
document.addEventListener('DOMContentLoaded', function() {
    // Aseta lomakkeiden event listenerit
    setupFormListeners();
    
    // Lataa tilastot oletuksena
    loadStats();
    
    // Automaattinen Carlos-gallery
    setInterval(rotateCarlos, 4000);
});

// Carlos-gallerian hallinta
function showCarlos(index) {
    // Piilota kaikki kuvat
    document.querySelectorAll('.carlos-img').forEach(img => {
        img.classList.remove('active');
    });
    
    // Poista aktiivinen luokka kaikista doteista
    document.querySelectorAll('.dot').forEach(dot => {
        dot.classList.remove('active');
    });
    
    // Näytä valittu kuva
    document.getElementById(`carlos${index}`).classList.add('active');
    document.querySelectorAll('.dot')[index - 1].classList.add('active');
    
    currentCarlos = index;
}

// Automaattinen kierto
function rotateCarlos() {
    currentCarlos = currentCarlos >= 3 ? 1 : currentCarlos + 1;
    showCarlos(currentCarlos);
}

// Lomakkeiden event listenerit
function setupFormListeners() {
    const beerForm = document.getElementById('beer-form');
    const fuelForm = document.getElementById('fuel-form');
    
    beerForm.addEventListener('submit', handleBeerSubmit);
    fuelForm.addEventListener('submit', handleFuelSubmit);
}

// Välilehtien vaihto
function showTab(tabName) {
    // Piilota kaikki välilehdet
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Poista aktiivinen luokka kaikista napeista
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Näytä valittu välilehti
    document.getElementById(tabName).classList.add('active');
    
    // Lisää aktiivinen luokka valittuun nappiyn
    event.target.classList.add('active');
    
    // Lataa tilastot jos tilastovälilehti avattiin
    if (tabName === 'stats-tab') {
        loadStats();
    }
}

// Oluen kirjaus
async function handleBeerSubmit(event) {
    event.preventDefault();
    
    const formData = {
        person_name: document.getElementById('person-name').value,
        beer_count: parseFloat(document.getElementById('beer-count').value),
        location: document.getElementById('beer-location').value || null,
        notes: document.getElementById('beer-notes').value || null
    };
    
    try {
        const response = await fetch(`${API_BASE}/beer`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            showNotification('Olut kirjattu onnistuneesti!', 'success');
            event.target.reset();
        } else {
            throw new Error('Kirjaus epäonnistui');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Virhe oluen kirjauksessa', 'error');
    }
}

// Tankkauksen kirjaus
async function handleFuelSubmit(event) {
    event.preventDefault();
    
    const formData = {
        fuel_liters: parseFloat(document.getElementById('fuel-liters').value),
        odometer_reading: parseFloat(document.getElementById('odometer-reading').value),
        location: document.getElementById('fuel-location').value || null,
        fuel_price_per_liter: parseFloat(document.getElementById('fuel-price').value) || 1.75,
        notes: document.getElementById('fuel-notes').value || null
    };
    
    try {
        const response = await fetch(`${API_BASE}/fuel`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            showNotification('Tankkaus kirjattu onnistuneesti!', 'success');
            event.target.reset();
        } else {
            throw new Error('Kirjaus epäonnistui');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Virhe tankkauksen kirjauksessa', 'error');
    }
}

// Tilastojen lataus
async function loadStats() {
    const period = document.getElementById('stats-period').value;
    const queryParam = period ? `?days=${period}` : '';
    
    try {
        // Lataa yhteenveto
        const response = await fetch(`${API_BASE}/stats/summary${queryParam}`);
        const data = await response.json();
        
        // Päivitä polttoainetilastot
        updateFuelStats(data.fuel_consumption);
        
        // Päivitä olutilastot
        updateBeerStats(data.beer_consumption);
        
        // Päivitä kaavio
        updateConsumptionChart(data);
        
    } catch (error) {
        console.error('Error loading stats:', error);
        showNotification('Virhe tilastojen latauksessa', 'error');
    }
}

// Päivitä polttoainetilastot
function updateFuelStats(fuelData) {
    const container = document.getElementById('fuel-stats');
    
    if (!fuelData || fuelData.length === 0) {
        container.innerHTML = '<p>Ei polttoainetietoja kulutuksen laskentaan<br><small>Tarvitaan vähintään 2 tankkausta baseline:n jälkeen</small></p>';
        return;
    }
    
    let html = '';
    fuelData.forEach(vehicle => {
        html += `
            <div class="stat-item">
                <span>Kulutus (trip)</span>
                <span class="stat-value">${vehicle.consumption_l_per_100km} l/100km</span>
            </div>
            <div class="stat-item">
                <span>Polttoainetta (kulutukseen)</span>
                <span class="stat-value">${vehicle.total_fuel_liters.toFixed(1)} l</span>
            </div>
            <div class="stat-item">
                <span>Ajettu matka (trip)</span>
                <span class="stat-value">${vehicle.total_distance_km.toFixed(0)} km</span>
            </div>
        `;
        
        if (vehicle.baseline_used) {
            html += `
                <div class="stat-item">
                    <span style="font-size: 0.9em; color: #718096;">Baseline: 316761 km</span>
                    <span style="font-size: 0.9em; color: #718096;">1. tankkaus ohitettu</span>
                </div>
            `;
        }
    });
    
    container.innerHTML = html;
}

// Päivitä olutilastot
function updateBeerStats(beerData) {
    const container = document.getElementById('beer-stats');
    
    if (!beerData || beerData.length === 0) {
        container.innerHTML = '<p>Ei olutietoja</p>';
        return;
    }
    
    let html = '';
    beerData.forEach(person => {
        html += `
            <div class="stat-item">
                <span>${person.person_name}</span>
                <span class="stat-value">${person.total_beers} 🍺 yhteensä</span>
            </div>
        `;
        
        if (person.has_distance_data && person.consumption_beers_per_100km > 0) {
            html += `
                <div class="stat-item">
                    <span>Kulutus</span>
                    <span class="stat-value">${person.consumption_beers_per_100km.toFixed(1)} 🍺/100km</span>
                </div>
            `;
        } else if (!person.has_distance_data) {
            html += `
                <div class="stat-item">
                    <span>Kulutus</span>
                    <span class="stat-value">Ei matkadataa</span>
                </div>
            `;
        }
    });
    
    container.innerHTML = html;
}

// Päivitä kulutuskaavio
function updateConsumptionChart(data) {
    const ctx = document.getElementById('consumption-chart').getContext('2d');
    
    // Tuhoaa vanhan kaavion jos olemassa
    if (consumptionChart) {
        consumptionChart.destroy();
    }
    
    // Valmista dataa kaaviolle
    const labels = [];
    const values = [];
    const colors = [];
    const borderColors = [];
    
    // Lisää polttoainetilastot
    data.fuel_consumption.forEach(item => {
        labels.push('Polttoaine (l/100km)');
        values.push(item.consumption_l_per_100km);
        colors.push('#3182ce');
        borderColors.push('#2c5282');
    });
    
    // Lisää oluttilastot (vain jos on matkadataa)
    data.beer_consumption.forEach(item => {
        if (item.has_distance_data && item.consumption_beers_per_100km > 0) {
            labels.push(`${item.person_name} (🍺/100km)`);
            values.push(item.consumption_beers_per_100km);
            colors.push('#f59e0b');
            borderColors.push('#d97706');
        }
    });
    
    // Jos ei ole dataa, näytä tyhjä kaavio
    if (labels.length === 0) {
        ctx.fillText('Ei tarpeeksi dataa kaaviolle', 50, 100);
        return;
    }
    
    consumptionChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Kulutus',
                data: values,
                backgroundColor: colors,
                borderColor: borderColors,
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Kulutusvertailu',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Kulutus per 100km'
                    }
                }
            }
        }
    });
}

// Historian lataus
async function loadHistory(type) {
    try {
        const response = await fetch(`${API_BASE}/${type}?limit=20`);
        const data = await response.json();
        
        const container = document.getElementById('history-content');
        
        if (!data || data.length === 0) {
            container.innerHTML = '<p>Ei historian tietoja</p>';
            return;
        }
        
        let html = '';
        data.forEach(item => {
            if (type === 'beer') {
                html += `
                    <div class="history-item">
                        <h4>${item.person_name} - ${item.beer_count} 🍺</h4>
                        <div class="history-meta">
                            ${new Date(item.logged_at).toLocaleString('fi-FI')}
                            ${item.location ? ` • ${item.location}` : ''}
                        </div>
                        ${item.notes ? `<p>${item.notes}</p>` : ''}
                    </div>
                `;
            } else if (type === 'fuel') {
                const consumption = item.distance_km > 0 ? ((item.fuel_liters / item.distance_km) * 100).toFixed(1) : 'N/A';
                const isBaselineOrAfter = item.odometer_reading >= 316761;
                const isFirstAfterBaseline = isBaselineOrAfter && item.distance_km === 0;
                
                html += `
                    <div class="history-item">
                        <h4>Tankkaus - ${item.fuel_liters}l ${isFirstAfterBaseline ? '(Baseline - ei kulutukseen)' : ''}</h4>
                        <div class="history-meta">
                            ${new Date(item.logged_at).toLocaleString('fi-FI')}
                            • Mittarilukema: ${item.odometer_reading.toFixed(0)} km
                            ${item.distance_km > 0 ? ` • Ajettu: ${item.distance_km.toFixed(0)} km • ${consumption} l/100km` : isFirstAfterBaseline ? ' • Baseline tankkaus (täysi tankki)' : ' • Ensimmäinen tankkaus'}
                            ${item.location ? ` • ${item.location}` : ''}
                        </div>
                        ${item.notes ? `<p>${item.notes}</p>` : ''}
                    </div>
                `;
            }
        });
        
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Error loading history:', error);
        showNotification('Virhe historian latauksessa', 'error');
    }
}

// Notifikaatioiden näyttäminen
function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    
    notification.textContent = message;
    notification.className = `notification ${type}`;
    notification.classList.remove('hidden');
    notification.classList.add('show');
    
    // Piilota 3 sekunnin kuluttua
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.classList.add('hidden');
        }, 300);
    }, 3000);
}