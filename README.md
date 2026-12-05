# Hermes plugins by ELIZA

Plugins for [Hermes Agent](https://github.com/NousResearch/hermes-agent) (Nous Research) by
[ELIZA AG](https://eliza.swiss).

| Plugin | What it does |
|---|---|
| [`eliza-chat`](eliza-chat/) | Talk to your Hermes agent in ELIZA Chat, the end-to-end encrypted messenger of ELIZA. The bot is its own chat device and only answers its owner. |

## Install

Requires Hermes v0.23 or later and Node 22 (or the Node that ships with Hermes).

```bash
hermes plugins install eliza-swiss/hermes-plugins/eliza-chat --enable
```

Then follow [eliza-chat/README.md](eliza-chat/README.md) (German): create a bot in ELIZA Chat
under Settings → Bots, copy the instructions and add the values to your profile's `.env`.
Updates: `hermes plugins update eliza-chat`.

## Source

This repository is published automatically from ELIZA's internal repository; each release is a
commit with a tag `eliza-chat-v<version>`. Please report issues to `hello@eliza.swiss`.

## License

MIT, see [LICENSE](LICENSE). Third-party packages bundled in `eliza-chat/bridge/` keep their own
licenses, listed in `eliza-chat/bridge/THIRD_PARTY_LICENSES.txt`.
