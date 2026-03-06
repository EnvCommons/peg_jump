from openreward.environments import Server
from env import PegJumpEnvironment

if __name__ == "__main__":
    server = Server([PegJumpEnvironment])
    server.run()
