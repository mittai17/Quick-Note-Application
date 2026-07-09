document.addEventListener('DOMContentLoaded', () => {
    const notesContainer = document.getElementById('notes-container');
    const noteInput = document.getElementById('note-input');
    const addNoteBtn = document.getElementById('add-note-btn');

    // Only run on pages with notes
    if (!notesContainer) return;

    const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

    // Fetch and display notes on load
    fetchNotes();

    addNoteBtn.addEventListener('click', () => {
        const text = noteInput.value.trim();
        if (text) {
            addNote(text);
        }
    });

    function fetchNotes() {
        fetch('/api/notes', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (response.status === 401) {
                window.location.href = '/login';
            }
            return response.json();
        })
        .then(data => {
            renderNotes(data);
        })
        .catch(err => console.error(err));
    }

    function renderNotes(notes) {
        notesContainer.innerHTML = '';
        notes.forEach(note => {
            const noteEl = document.createElement('div');
            noteEl.className = 'p-4 border border-gray-200 rounded-md bg-gray-50 flex justify-between items-start';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'flex-grow mr-4';
            
            // XSS protection: set textContent instead of innerHTML
            const textP = document.createElement('p');
            textP.className = 'text-gray-800 whitespace-pre-wrap';
            textP.textContent = note.data;
            
            const dateSpan = document.createElement('span');
            dateSpan.className = 'text-xs text-gray-500 mt-2 block';
            dateSpan.textContent = new Date(note.date).toLocaleString();

            contentDiv.appendChild(textP);
            contentDiv.appendChild(dateSpan);

            const actionsDiv = document.createElement('div');
            actionsDiv.className = 'flex space-x-2';

            const editBtn = document.createElement('button');
            editBtn.className = 'text-sm text-blue-600 hover:text-blue-800';
            editBtn.textContent = 'Edit';
            editBtn.onclick = () => enableEditMode(noteEl, note);

            const deleteBtn = document.createElement('button');
            deleteBtn.className = 'text-sm text-red-600 hover:text-red-800';
            deleteBtn.textContent = 'Delete';
            deleteBtn.onclick = () => {
                if(confirm("Are you sure you want to delete this note?")) {
                    deleteNote(note.id);
                }
            };

            actionsDiv.appendChild(editBtn);
            actionsDiv.appendChild(deleteBtn);

            noteEl.appendChild(contentDiv);
            noteEl.appendChild(actionsDiv);
            notesContainer.appendChild(noteEl);
        });
    }

    function enableEditMode(noteEl, note) {
        noteEl.innerHTML = '';
        
        const textarea = document.createElement('textarea');
        textarea.className = 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 mb-2';
        textarea.rows = 3;
        textarea.value = note.data;

        const saveBtn = document.createElement('button');
        saveBtn.className = 'bg-green-600 hover:bg-green-700 text-white font-bold py-1 px-3 rounded focus:outline-none text-sm mr-2';
        saveBtn.textContent = 'Save';
        saveBtn.onclick = () => {
            const updatedText = textarea.value.trim();
            if(updatedText) {
                updateNote(note.id, updatedText);
            }
        };

        const cancelBtn = document.createElement('button');
        cancelBtn.className = 'bg-gray-500 hover:bg-gray-600 text-white font-bold py-1 px-3 rounded focus:outline-none text-sm';
        cancelBtn.textContent = 'Cancel';
        cancelBtn.onclick = () => fetchNotes(); // Re-render

        noteEl.appendChild(textarea);
        noteEl.appendChild(saveBtn);
        noteEl.appendChild(cancelBtn);
    }

    function addNote(text) {
        fetch('/api/notes', {
            method: 'POST',
            body: JSON.stringify({ note: text }),
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            }
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                noteInput.value = '';
                fetchNotes();
            } else {
                alert(data.error || 'Failed to add note');
            }
        });
    }

    function updateNote(id, text) {
        fetch(`/api/notes/${id}`, {
            method: 'PUT',
            body: JSON.stringify({ note: text }),
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            }
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                fetchNotes();
            } else {
                alert(data.error || 'Failed to update note');
            }
        });
    }

    function deleteNote(id) {
        fetch(`/api/notes/${id}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            }
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                fetchNotes();
            } else {
                alert(data.error || 'Failed to delete note');
            }
        });
    }
});
