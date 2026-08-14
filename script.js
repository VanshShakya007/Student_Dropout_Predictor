async function makePrediction(event) {
    if (event) event.preventDefault(); // Prevents page refresh/flicker

    const payload = {
        age: document.getElementById('age').value,
        course: document.getElementById('course').value,
        scholarship: document.getElementById('scholarship').value,
        tuition: document.getElementById('tuition').value,
        grade: document.getElementById('grade').value
    };

    const resultDiv = document.getElementById('result');
    resultDiv.style.display = 'block';
    resultDiv.className = 'result-box loading';
    resultDiv.innerText = 'Calculating prediction...';

    try {
        const response = await fetch('http://127.0.0.1:5000/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            if (data.prediction === 'Dropout') {
                resultDiv.className = 'result-box dropout';
                resultDiv.innerHTML = `⚠️ High Risk: Likely to Dropout<br>Probability: ${data.dropout_probability}%`;
            } else {
                resultDiv.className = 'result-box not-dropout';
                resultDiv.innerHTML = `✅ Low Risk: Likely to Continue<br>Dropout Risk: ${data.dropout_probability}%`;
            }
        } else {
            resultDiv.className = 'result-box dropout';
            resultDiv.innerText = `Backend Error: ${data.message || 'Unknown error'}`;
        }
    } catch (error) {
        console.error('Connection Error:', error);
        resultDiv.className = 'result-box dropout';
        resultDiv.innerText = 'Error connecting to backend server.';
    }
}

// Open modal and load student records
async function openRecordsModal(event) {
    if (event) event.preventDefault();
    const modal = document.getElementById('recordsModal');
    modal.style.display = 'block';
    await fetchRecordsOnly();
}

// Helper to fetch and render records without affecting modal display state
async function fetchRecordsOnly() {
    const recordsBody = document.getElementById('recordsBody');
    const selectAllCheckbox = document.getElementById('selectAll');
    if (selectAllCheckbox) selectAllCheckbox.checked = false;

    try {
        const response = await fetch('http://127.0.0.1:5000/records');
        const records = await response.json();

        recordsBody.innerHTML = '';
        if (records.length === 0) {
            recordsBody.innerHTML = '<tr><td colspan="11">No student records saved yet.</td></tr>';
            return;
        }

        records.forEach(r => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td><input type="checkbox" class="record-checkbox" value="${r.id}"></td>
                <td>${r.id}</td>
                <td>${r.age}</td>
                <td>${r.course}</td>
                <td>${r.scholarship}</td>
                <td>${r.tuition}</td>
                <td>${r.grade}</td>
                <td style="color: ${r.prediction === 'Dropout' ? 'red' : 'green'}; font-weight: bold;">${r.prediction}</td>
                <td>${r.probability}%</td>
                <td>${r.date}</td>
                <td>
                    <button type="button" class="btn-row-delete" onclick="deleteSingleRecord(event, ${r.id})" title="Delete Record">🗑️</button>
                </td>
            `;
            recordsBody.appendChild(row);
        });
    } catch (error) {
        recordsBody.innerHTML = '<tr><td colspan="11">Error loading records from server.</td></tr>';
    }
}

function closeRecordsModal() {
    document.getElementById('recordsModal').style.display = 'none';
}

// Select/Deselect All Checkboxes
function toggleSelectAll(selectAllCheckbox) {
    const checkboxes = document.querySelectorAll('.record-checkbox');
    checkboxes.forEach(cb => cb.checked = selectAllCheckbox.checked);
}

// Delete Single Record
async function deleteSingleRecord(event, id) {
    if (event) event.preventDefault();

    try {
        const response = await fetch(`http://127.0.0.1:5000/delete-record/${id}`, { method: 'DELETE' });
        if (response.ok) {
            await fetchRecordsOnly();
        } else {
            alert('Failed to delete record.');
        }
    } catch (err) {
        alert('Error connecting to backend.');
    }
}

// Delete Selected Records
async function deleteSelectedRecords(event) {
    if (event) event.preventDefault();

    const selectedBoxes = document.querySelectorAll('.record-checkbox:checked');
    const idsToDelete = Array.from(selectedBoxes).map(cb => parseInt(cb.value));

    if (idsToDelete.length === 0) return;

    try {
        const response = await fetch('http://127.0.0.1:5000/delete-multiple', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ids: idsToDelete })
        });

        if (response.ok) {
            await fetchRecordsOnly();
        } else {
            alert('Failed to delete selected records.');
        }
    } catch (err) {
        alert('Error connecting to backend.');
    }
}

// Clear All Records
async function clearAllRecords(event) {
    if (event) event.preventDefault();

    try {
        const response = await fetch('http://127.0.0.1:5000/clear-records', { method: 'DELETE' });
        if (response.ok) {
            await fetchRecordsOnly();
        } else {
            alert('Failed to clear records.');
        }
    } catch (err) {
        alert('Error connecting to backend.');
    }
}