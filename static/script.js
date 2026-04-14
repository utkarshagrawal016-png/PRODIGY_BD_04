let allUsers = [];
let currentEditId = null;
async function addUser() {
    const name = document.getElementById("name").value;
    const email = document.getElementById("email").value;

    let url = '/users';
    let method = "POST";

    if (currentEditId){
        url = `/users/${currentEditId}`;
        method = "PUT";
    }

    const res = await fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email })
    });

    const data = await res.json();

    alert(data.message);

    fetchUsers();

    document.getElementById("name").value = "";
    document.getElementById("email").value = "";
}

async function fetchUsers() {
    const res = await fetch('/users');
    const data = await res.json();
    allUsers = data.users;
    document.getElementById("source").innerText = data.source;
    document.getElementById("time").innerText = data.response_time_ms + " ms";
    document.getElementById("status").innerText = data.source === "redis cache" ? "⚡ Cached" : "🗄 Fresh Data";
    document.getElementById("cacheHits").innerText = data.cache_hits;

    renderUsers(allUsers);
}

function renderUsers(users) {
    let rows = "";

    users.forEach(user => {
        rows += `
            <tr>
                <td>${user.name}</td>
                <td>${user.email}</td>
                <td>
                    <button class="edit-btn" onclick="editUser('${user._id}', '${user.name}', '${user.email}')">
                        Edit
                    </button>

                    <button class="delete-btn" onclick="deleteUser('${user._id}')">
                        Delete
                    </button>
                </td>
            </tr>
        `;
    });

    document.getElementById("userTable").innerHTML = rows;
}

async function searchUsers() {
    const query = document.getElementById("searchInput").value.toLowerCase();

    const filtered = allUsers.filter(user => user.name.toLowerCase().includes(query));

    renderUsers(filtered)
}

function editUser(id, name, email) {
    document.getElementById("name").value = name;
    document.getElementById("email").value = email;

    currentEditId = id;

    document.querySelector(".card button").innerText = "✏ Update User";
}

async function deleteUser(id) {
    const res = await fetch(`/users/${id}`, {
        method: 'DELETE'
    });

    const data = await res.json();

    alert(data.message);

    fetchUsers();
}

async function clearCache() {
    const res = await fetch('/clear-cache', {
        method: 'DELETE'
    });

    const data = await res.json();

    alert(data.message);

    document.getElementById("source").innerText = "-";
    document.getElementById("time").innerText = "-";
    document.getElementById("status").innerText = "Cache Cleared";
}