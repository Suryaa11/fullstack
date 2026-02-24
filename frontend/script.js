const API_URL = "http://127.0.0.1:5000/tasks";

let currentPage = 1;
let currentStatus = "";
const limit = 5;

async function fetchTasks() {
    let url = `${API_URL}?page=${currentPage}&limit=${limit}`;
    if (currentStatus) {
        url += `&status=${currentStatus}`;
    }

    const res = await fetch(url);
    const data = await res.json();

    const list = document.getElementById("taskList");
    list.innerHTML = "";

    data.tasks.forEach(task => {
        const li = document.createElement("li");
        li.innerHTML = `
            ${task.title} - ${task.status}
            <button onclick="completeTask(${task.id})">✔</button>
            <button onclick="deleteTask(${task.id})">❌</button>
        `;
        list.appendChild(li);
    });

    document.getElementById("pageInfo").innerText =
        `Page ${data.page} | Total Tasks: ${data.total}`;
}

async function addTask() {
    const input = document.getElementById("taskInput");

    await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: input.value })
    });

    input.value = "";
    fetchTasks();
}

async function completeTask(id) {
    await fetch(`${API_URL}/${id}`, { method: "PUT" });
    fetchTasks();
}

async function deleteTask(id) {
    await fetch(`${API_URL}/${id}`, { method: "DELETE" });
    fetchTasks();
}

function setFilter(status) {
    currentStatus = status;
    currentPage = 1;
    fetchTasks();
}

function nextPage() {
    currentPage++;
    fetchTasks();
}

function prevPage() {
    if (currentPage > 1) {
        currentPage--;
        fetchTasks();
    }
}

fetchTasks();