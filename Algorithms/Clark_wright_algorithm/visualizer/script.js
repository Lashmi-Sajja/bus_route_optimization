document.addEventListener('DOMContentLoaded', () => {
    const routeContainer = document.getElementById('route-container');

    async function fetchData(url) {
        const response = await fetch(url);
        return response.text();
    }

    function parseCSV(csv) {
        const lines = csv.trim().split('\n');
        const headers = lines[0].split(',').map(h => h.trim());
        return lines.slice(1).map(line => {
            const values = line.split(',');
            const obj = {};
            headers.forEach((header, index) => {
                // This is a simplified parser. It doesn't handle commas inside quotes.
                // For this specific data, we can handle the known cases.
                if (header === 'Halt' && values.length > headers.length) {
                    obj[header] = values.slice(index).join(',').trim();
                } else {
                    obj[header] = values[index] ? values[index].trim() : '';
                }
            });
            return obj;
        });
    }

    Promise.all([
        fetchData('data/students.csv'),
        fetchData('data/route.csv')
    ]).then(([studentData, routeData]) => {
        const students = parseCSV(studentData).filter(student => student.Route === '6.0');
        console.log('Students on Route 6:', students);

        const route = parseCSV(routeData);
        console.log('Route Stops:', route);

        const studentsByHalt = students.reduce((acc, student) => {
            const halt = student.Halt.replace(/"/g, ''); // Remove quotes from halt name
            if (!acc[halt]) {
                acc[halt] = [];
            }
            acc[halt].push(student);
            return acc;
        }, {});
        console.log('Students grouped by halt:', studentsByHalt);

        route.forEach(stop => {
            if (!stop || !stop['Stop Name']) return; // Skip empty or invalid rows

            const stopDiv = document.createElement('div');
            stopDiv.className = 'stop';

            const stopHeader = document.createElement('div');
            stopHeader.className = 'stop-header';
            stopHeader.innerHTML = `<span>${stop['Stop No.'] || ''}. ${stop['Stop Name'] || ''}</span><span>${stop.Time || ''}</span>`;
            stopDiv.appendChild(stopHeader);

            const stopName = stop['Stop Name'].replace(/"/g, '');
            const studentsAtStop = studentsByHalt[stopName];
            if (studentsAtStop) {
                const studentList = document.createElement('ul');
                studentList.className = 'student-list';
                studentsAtStop.forEach(student => {
                    const studentItem = document.createElement('li');
                    studentItem.textContent = `${student.Name} (${student.Roll.No})`;
                    studentList.appendChild(studentItem);
                });
                stopDiv.appendChild(studentList);
            }

            routeContainer.appendChild(stopDiv);
        });
    }).catch(error => {
        console.error('Error processing data:', error);
    });
});
