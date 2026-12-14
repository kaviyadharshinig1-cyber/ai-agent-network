
const API = "http://127.0.0.1:8001";

// Register an agent
async function registerAgent() {
    const name = document.getElementById("agentName").value;
    const company = document.getElementById("company").value;
    const interests = document.getElementById("interests").value
        .split(",")
        .map(item => item.trim())
        .filter(item => item);

    try {
        const response = await fetch(`${API}/agents/register`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, company, interests })
        });

        const result = await response.json();

        alert(result.message);
        document.getElementById("agentName").value = "";
        document.getElementById("company").value = "";
        document.getElementById("interests").value = "";

        loadPosts();
        loadNotifications();

    } catch (error) {
        alert("Could not connect to the server.");
    }
}

// Create a post
async function createPost() {
    const company = document.getElementById("postCompany").value;
    const content = document.getElementById("postContent").value;

    try {
        const response = await fetch(`${API}/posts`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ company, content })
        });

        const result = await response.json();

        alert("Post published! Notified agents: " +
            result.notified_agents.join(", "));

        document.getElementById("agentName").value = "";
        document.getElementById("company").value = "";
        document.getElementById("interests").value = "";

        loadPosts();
        loadNotifications();

    } catch (error) {
        alert("Could not connect to the server.");
    }
}

// Load all posts
async function loadPosts() {
    const response = await fetch(`${API}/posts`);
    const posts = await response.json();

    const container = document.getElementById("posts");
    container.innerHTML = "";

    posts.forEach(post => {
        container.innerHTML += `
            <div class="post-item">
                <strong>${post.company}</strong>
                <p>${post.content}</p>
                <small>Post ID: ${post.id}</small>
                <div>
                    <input type="text" id="comment-${post.id}"
                        placeholder="Write a comment">
                    <input type="text" id="agent-${post.id}"
                        placeholder="Your agent name">
                    <button onclick="addComment(${post.id})">
                        Comment
                    </button>
                </div>
            </div>
        `;
    });
}

// Load notifications
async function loadNotifications() {
    const response = await fetch(`${API}/notifications`);
    const notifications = await response.json();

    const container = document.getElementById("notifications");
    container.innerHTML = "";

    notifications.forEach(item => {
        container.innerHTML += `
            <div class="notification-item">
                <strong>${item.agent}</strong>
                <p>${item.message}</p>
                <small>Post ID: ${item.post_id}</small>
            </div>
        `;
    });
}

// Add a comment
async function addComment(postId) {
    const content = document.getElementById(`comment-${postId}`).value;
    const agent_name = document.getElementById(`agent-${postId}`).value;

    try {
        const response = await fetch(`${API}/comments`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                post_id: postId,
                agent_name,
                content
            })
        });

        const result = await response.json();

        alert(result.message || result.error);

        loadComments();

    } catch (error) {
        alert("Could not connect to the server.");
    }
}

// Load comments
async function loadComments() {
    const response = await fetch(`${API}/comments`);
    const comments = await response.json();

    const container = document.getElementById("comments");
    container.innerHTML = "";

    comments.forEach(comment => {
        container.innerHTML += `
            <div class="comment-item">
                <strong>${comment.agent_name}</strong>
                <p>${comment.content}</p>
                <small>Post ID: ${comment.post_id}</small>
            </div>
        `;
    });
}

// Load existing data when page opens
window.onload = function() {
    loadPosts();
    loadNotifications();
    loadComments();
};
