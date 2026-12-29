from mcp.server.mcpserver.exceptions import ToolError

from server.db import connection

# Only these types can be superseded (enforced in the database by migration 003).
SUPERSEDABLE_TYPES = {"decision", "goal"}


def append_entry(type: str, text: str, author: str, replaces: list[int] | None = None, 
                 completes: list[int] | None = None) -> dict:
    
    replaces = sorted(set(replaces or []))  # sorted for a stable lock order
    completes = sorted(set(completes or []))

    if replaces and type not in SUPERSEDABLE_TYPES:
        raise ToolError(f"Only decisions and goals can replace entries; got type '{type}'.")

    with connection() as conn:
        if len(replaces) > 0:
            # Lock the target rows: another writer touching them now waits until we commit.
            # ORDER BY id: every writer locks rows in the same order, so two calls can't deadlock.
            rows = conn.execute(
                "SELECT id, type, status FROM entries WHERE id = ANY(%s) ORDER BY id FOR UPDATE",
                (replaces,),
            ).fetchall()

            # Verify while we hold the locks. Collect every problem so the model can fix all in one retry.
            found = {row["id"] for row in rows}
            problems = [f"#{i} doesn't exist" for i in replaces if i not in found]
            for row in rows:
                if row["type"] != type:
                    problems.append(f"#{row['id']} is a {row['type']}, expected {type}")
                elif row["status"] != "active":
                    problems.append(f"#{row['id']} is not active (status: {row['status']})")
            if len(problems) > 0:
                # Raising leaves the `with` block, so the transaction rolls back and the locks are released.
                raise ToolError("Nothing was saved: " + "; ".join(problems) + ".")

            # Safe without extra conditions: we verified these rows and still hold their locks.
            conn.execute("UPDATE entries SET status = 'superseded' WHERE id = ANY(%s)", (replaces,))

        if len(completes) > 0:
            rows = conn.execute(
                    "SELECT id, type, status FROM entries WHERE id = ANY(%s) ORDER BY id FOR UPDATE",
                    (completes,),
            ).fetchall()

            found = {row["id"] for row in rows}
            problems = [f"#{i} doesn't exist" for i in completes if i not in found]

            for row in rows:
                if row["type"] != "task":
                    problems.append(f"#{row['id']} is a {row['type']}, expected task")
                elif row["status"] != "active":
                    problems.append(f"#{row['id']} is not active (status: {row['status']})")
            if len(problems) > 0:
                # Raising leaves the `with` block, so the transaction rolls back and the locks are released.
                raise ToolError("Nothing was saved: " + "; ".join(problems) + ".")
            conn.execute("UPDATE entries SET status = 'done' WHERE id = ANY(%s)", (completes,))

        # TODO: find out if it is necessary to return all the columns? maybe model only needs a handful
        sql = "INSERT INTO entries (type, text, author, replaces, completes) VALUES (%s, %s, %s, %s, %s) RETURNING *"
        return conn.execute(sql, (type, text, author, replaces, completes)).fetchone()
