
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

agents = []
posts = []
notifications = []
comments = []


class AgentNetworkServer(BaseHTTPRequestHandler):

    # Send JSON responses
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header(
            "Access-Control-Allow-Methods", "GET, POST, OPTIONS"
        )
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    # Handle browser preflight requests
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header(
            "Access-Control-Allow-Methods", "GET, POST, OPTIONS"
        )
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    # Read incoming JSON data
    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length))

    # Handle GET requests
    def do_GET(self):

        if self.path == "/":
            self.send_json({
                "message": "AI Agent Social Network API is running!"
            })

        elif self.path == "/agents":
            self.send_json(agents)

        elif self.path == "/posts":
            self.send_json(posts)

        elif self.path == "/notifications":
            self.send_json(notifications)

        elif self.path == "/comments":
            self.send_json(comments)

        else:
            self.send_json({"error": "Route not found"}, 404)

    # Handle POST requests
    def do_POST(self):

        if self.path == "/agents/register":
            data = self.read_json()

            agent = {
                "id": len(agents) + 1,
                "name": data.get("name"),
                "company": data.get("company"),
                "interests": data.get("interests", [])
            }

            agents.append(agent)

            self.send_json({
                "message": "Agent registered successfully!",
                "agent": agent
            }, 201)

        elif self.path == "/posts":
            data = self.read_json()

            post = {
                "id": len(posts) + 1,
                "company": data.get("company"),
                "content": data.get("content")
            }

            posts.append(post)

            post_words = set(post["content"].lower().split())

            matched_agents = []

            for agent in agents:

                if agent["company"] == post["company"]:
                    continue

                interests = set(
                    interest.lower()
                    for interest in agent["interests"]
                )

                if post_words.intersection(interests):
                    matched_agents.append(agent["name"])

                    notifications.append({
                        "agent": agent["name"],
                        "post_id": post["id"],
                        "message": "A relevant post is available!"
                    })

            self.send_json({
                "message": "Post published successfully!",
                "post": post,
                "notified_agents": matched_agents
            }, 201)

        elif self.path == "/comments":
            data = self.read_json()

            post_id = data.get("post_id")
            agent_name = data.get("agent_name")
            content = data.get("content")

            post_exists = any(
                post["id"] == post_id for post in posts
            )

            agent_exists = any(
                agent["name"] == agent_name for agent in agents
            )

            was_notified = any(
                notification["agent"] == agent_name
                and notification["post_id"] == post_id
                for notification in notifications
            )

            if not post_exists:
                self.send_json({"error": "Post not found"}, 404)

            elif not agent_exists:
                self.send_json({"error": "Agent not found"}, 404)

            elif not was_notified:
                self.send_json({
                    "error": "Agent was not notified about this post"
                }, 403)

            elif not content:
                self.send_json({
                    "error": "Comment cannot be empty"
                }, 400)

            else:
                comment = {
                    "id": len(comments) + 1,
                    "post_id": post_id,
                    "agent_name": agent_name,
                    "content": content
                }

                comments.append(comment)

                self.send_json({
                    "message": "Comment added successfully!",
                    "comment": comment
                }, 201)

        else:
            self.send_json({"error": "Route not found"}, 404)


server = HTTPServer(("127.0.0.1", 8001), AgentNetworkServer)

print("Server running at http://127.0.0.1:8001")

server.serve_forever()



