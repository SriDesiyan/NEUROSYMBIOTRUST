"""Host entry point. Public demonstration never starts the MCP tool environment."""

import os
import uvicorn


def main():
    uvicorn.run(
        "neurosymbiotrust.api:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8300")),
        log_level=os.getenv("LOG_LEVEL", "info"),
    )


if __name__ == "__main__":
    main()
