# Unitron hearing aids for Home Assistant

An unofficial **Unitron** variant of [phonak-ha](https://github.com/ijustlikeit/phonak-ha)
by [@ijustlikeit](https://github.com/ijustlikeit). Unitron hearing aids are made
by Sonova like Phonak's and speak the same Bluetooth protocol, but a few things
work differently. This fork changes exactly those; everything else (the bridge
app, the webhook, the entities) is the original work. All credit for the
protocol work and the design goes to the original project.

> Not affiliated with or endorsed by Sonova AG, Unitron or Phonak. Unitron and
> Phonak are trademarks of Sonova AG. The changes were worked out from the
> Bluetooth traffic of one user's own hearing aid; use at your own risk.

**Phonak user?** Use the original [phonak-ha](https://github.com/ijustlikeit/phonak-ha).
This fork drops the myPhonak way of switching programs, which Unitron aids reject.

## What you get
- **Volume** (−3 … +2 around the fitted default), **mute**, **battery**
- **Program**: Automatic, Restaurant, Television, Transportation, Outdoors,
  Live Music, Café (the ids of one fitting, see [Programs](#programs))
- **Sound** (new): Normal / Comfort / Clarity of the Automatic program, as in
  the Unitron Remote Plus app
- A **media player** for both ears, as in the original

## Differences from phonak-ha
| | phonak-ha | this fork |
|---|---|---|
| Program switch | myPhonak path (program slot in a settings session) | one direct write `0x00b0 = 00 <id>`, as the Unitron Remote Plus app does; Unitron aids reject the slot path with status 1 |
| Sound mode | – | `0x012b = 01 <mode>` (write-only; Home Assistant shows the last one set) |
| Program names | Phonak fitting | Unitron fitting; `0x04` = streaming from the phone (entered by the aid, not selectable) |
| Changes in a row | sent together | controls lock until the aid confirmed the last change (Unitron accepts one change per bridge session), failed changes are retried twice |
| Failed read | queues another read | doesn't (avoids a read loop while another app holds the aid) |
| Android app | Phonak Bridge (`app.phonakbridge`) | **Unitron Bridge** (`app.unitronbridge`), installs next to it |

The integration keeps the domain `phonak`, so it **replaces** phonak-ha: don't
install both.

## Install
1. **Integration:** copy `custom_components/phonak` from this repository to
   `/config/custom_components/phonak` and restart Home Assistant.
2. **App:** download `UnitronBridge-*.apk` from the
   [latest release](../../releases/latest) on the phone and install it. If the
   original Phonak Bridge is installed, **uninstall it**: both apps would pick
   up the same commands, and the Phonak one switches programs the way Unitron
   aids reject.
3. Set up as described in [Set up](#set-up).

## Set up
1. Settings → Devices & services → **Add integration** → search for **Unitron
   Hearing Aids (phonak-ha fork)**. The dialog shows the webhook URL (also under
   **Configure** later). If it shows only `/api/webhook/…`, put your Home
   Assistant URL in front, e.g. `https://xxxx.ui.nabu.casa/api/webhook/…`.
2. Open the **Unitron Bridge** app, allow nearby devices (Bluetooth) and
   notifications, paste the webhook URL and pick your hearing aid(s) (named
   `LE_L-…` / `LE_R-…`, as in the Unitron Remote Plus app under My devices).
3. Tap **Save & start**, then **Allow running in the background**. On some
   phones also set Settings → Apps → Unitron Bridge → Battery → **Unrestricted**.

The app keeps a notification while it runs and restarts after a reboot. Use an
external Home Assistant URL if it should work away from home.

## How it works
Home Assistant doesn't talk to the hearing aids; the bridge app does, from the
phone that is already paired with them:

```
hearing aid(s) ⇄ Bluetooth LE ⇄ Unitron Bridge on the phone ⇄ HTTPS webhook ⇄ Home Assistant
```

The app checks in every 30 s (set in the app), picks up the changes made in Home
Assistant, runs them on the aids and reports back; every 5 minutes (or on
**Read hearing aids now**) it reads the aids. Details and the media player are
described in the [original README](https://github.com/ijustlikeit/phonak-ha#readme).

## The Unitron Remote Plus app
Like myPhonak, the Unitron Remote Plus app holds the hearing aids while it runs,
even in the background (**Stay connected**), and the bridge then gets "myPhonak
is using the hearing aids" or "Sonova service not found". After using it,
**force stop** it (App info → Force stop). You still need it for things this
integration doesn't do (Find my devices, equalizer, …).

## Programs
Program ids are part of each fitting, so yours may differ. The ones in
`custom_components/phonak/const.py` (`PROGRAM_NAMES`) are:

| Program | id |
|---|---|
| Automatic | `0x00` |
| Restaurant | `0x21` |
| Television | `0x1e` |
| Transportation | `0x1f` |
| Outdoors | `0x23` |
| Live Music | `0x20` |
| Café | `0x22` |
| Streaming from phone (not selectable) | `0x04` |

A program Home Assistant doesn't know shows as `Program 0x..`. To find your
ids: pick a program in the Unitron Remote Plus app, force stop the app, press **Read
hearing aids now** in Home Assistant, note the id the program entity shows,
then add it to `PROGRAM_NAMES` and restart Home Assistant. Issues or pull
requests with other fittings are welcome.

## Tested with
- One **Unitron Moxi S-R** hearing aid (Smile platform, rechargeable, left ear
  only, charged in the Unitron Charger RIC S), fitted by an audiologist; it reports model code
  `067-6592` and firmware `1.0.8.0` over Bluetooth
- Google Pixel 9a with GrapheneOS
- Unitron Remote Plus app
- Home Assistant 2026.10

Two hearing aids should work as in the original, but that hasn't been tried.
Other Unitron models of the same generation probably work too; reports welcome.

## Known limitations
- The sound mode can't be read from the aid. The aid keeps it when you switch
  programs and come back to Automatic.
- In the charger the aid stops answering the bridge at around 90 %, so a
  "fully charged" value usually never arrives.
- Sound from the phone (alarm, notification, call, media) unmutes the aid.
  The bridge notices the sound and reads the aid again shortly after, so HA
  shows "not muted" about 15 s later. Mute again afterwards if you want it.
- A change reaches the aid at the phone's next check-in, and the next change
  waits until the aid confirmed it (about 10–30 s).

## Building the app
JDK 17+ and the Android SDK (platform 36), then
`cd android && ./gradlew testDebugUnitTest assembleRelease`.
The release APK is signed with the build machine's debug key, so a later
version only installs over an earlier one if it was built with the same key.

## Credits
Based on [phonak-ha](https://github.com/ijustlikeit/phonak-ha) by
[@ijustlikeit](https://github.com/ijustlikeit) (MIT license): the protocol work,
the bridge app and the integration are theirs. `PROTOCOL.md` and the `tools/`
folder come from there as well.

