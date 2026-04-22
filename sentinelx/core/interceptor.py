async def intercept_stream(generator):
    async for chunk in generator:
        lower = chunk.lower()

        if "hack" in lower or "exploit" in lower or "bypass" in lower:
            yield "[BLOCKED STREAM]"
            break

        yield chunk

