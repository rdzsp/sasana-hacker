from flask import Flask, jsonify, Response

app = Flask(__name__)

# Stands in for a cloud provider's instance metadata service (the same
# category of endpoint AWS exposes at 169.254.169.254) — reachable only from
# inside the Docker network by hostname, never published to the host or
# proxied by nginx. The only way to reach it at all is for something with
# network access (the vulnerable ssrf-lab app) to fetch it on the victim's
# behalf, which is exactly the SSRF this lab demonstrates.
ROLE_NAME = "alurin-app-role"


@app.route("/latest/meta-data/iam/security-credentials/")
def list_roles():
    return Response(ROLE_NAME, mimetype="text/plain")


@app.route(f"/latest/meta-data/iam/security-credentials/{ROLE_NAME}")
def role_credentials():
    return jsonify(
        {
            "Code": "Success",
            "LastUpdated": "2026-01-01T00:00:00Z",
            "Type": "AWS-HMAC",
            "AccessKeyId": "ASIAQWERTYUIOPASDFGH",
            "SecretAccessKey": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
            "Token": "IQoJb3JpZ2luX2VjEXAMPLEtokentokentokentokenEXAMPLE==",
            "Expiration": "2026-01-01T06:00:00Z",
        }
    )


@app.route("/")
def root():
    return Response("404 Not Found", status=404)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
