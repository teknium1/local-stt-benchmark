import asyncio, edge_tts, json, subprocess, os
S=["Rebase my branch onto origin main and force push with lease.","Open a pull request against the hermes agent repo and tag it as a bug fix.","Check why the systemd service keeps restarting on the staging box.","Run pytest on the tests gateway folder and show me the failures.","Add a retry with exponential backoff to the Telegram adapter.","Can you grep the logs for a four oh one from the OpenRouter API?","Upgrade the Postgres container and re-run the Alembic migration.","Write a TypeScript hook that debounces the search input.","Spin up a Docker container with CUDA and install PyTorch.","Remind me tomorrow at nine thirty to email Priya about the invoice.","Switch the default model to Claude Opus and set reasoning effort to low.","Convert this JSON file to YAML and commit it."]
V=["en-US-AriaNeural","en-GB-SoniaNeural","en-IN-PrabhatNeural"]
async def sv(s,v,p):
    for k in range(6):
        try: return await edge_tts.Communicate(s,v).save(p)
        except Exception as e:
            await asyncio.sleep(2+2*k)
    raise SystemExit("tts blocked "+v)
async def main():
    o=[]
    for v in V:
        for i,s in enumerate(S):
            p=f"data/jargon/{v}{i}"; await sv(s,v,p+".mp3")
            subprocess.run([os.environ["FF"],"-v","error","-y","-i",p+".mp3","-ar","16000","-ac","1",p+".wav"],check=True); o.append((p+".wav",s))
    json.dump(o,open("data/jargon/s.json","w"))
asyncio.run(main())
