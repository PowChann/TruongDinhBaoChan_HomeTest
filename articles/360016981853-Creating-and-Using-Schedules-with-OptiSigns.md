# Creating and Using Schedules with OptiSigns

Article URL: https://support.optisigns.com/hc/en-us/articles/360016981853-Creating-and-Using-Schedules-with-OptiSigns

### In this article, we'll show you how to build a schedule, fill it with one-time and repeating events, and put it on your screens.

- [What You'll Need and How It Works](#WhatYoullNeed)
- [Create a Schedule](#CreateASchedule)
- [Manage Your Schedule](#ManageYourSchedule)
- [Assign a Schedule to Your Screens](#AssignAScheduleToYourScreens)
- [Overlaps and Time Zones](#OverlapsAndTimeZones)
- [Troubleshooting and Frequently Asked Questions](#TroubleshootingAndFAQ)

A schedule plays the right content at the right time on every screen that uses it.

---

## What You'll Need

- An OptiSigns account on the **Standard** plan or above. On the Free plan you can explore Schedules, but an upgrade banner appears and putting a schedule on a screen needs a paid plan. See [OptiSigns Pricing](https://www.optisigns.com/pricing).
- At least one asset or playlist to schedule.
- Permission to edit schedules, and permission to edit screens if you will assign the schedule yourself.

### How Schedules Work

A schedule is a calendar of **events**. Each event plays one asset or one playlist from a start time to an end time, either once or on a repeating pattern. A screen set to a schedule plays whichever event is active at that moment. When no event is active, it plays the schedule's **default content**, or nothing if none is set.

---

## Create a Schedule

Click **Schedules** in the top navigation bar, then click **Create Schedule** above your schedule list.

The **New Schedule** window opens. Type a name for your schedule, then click **Create**. The new schedule opens on its calendar, ready for events. You can rename it at any time by clicking its name above the calendar.

### Add an Event

Click **Add Event** in the toolbar above the calendar.

You can also click and drag across the calendar, over the days and hours you want. When you let go, the **Add Event** window opens with that start and end already filled in.

In the **Add Event** window, choose what the event plays:

- **Asset** - Click **Change** to open the asset library, select one asset, then click **Select**.
- **Playlist** - Click **Playlist**, then pick a playlist from the list.

Next, set the rest of the event:

- **Start** and **End** - The date and time the event begins and ends.
- **Repeat** - Whether the event happens once or repeats. See [Make an Event Repeat](#MakeAnEventRepeat).
- **Scale** - For an asset, how it fills the screen: **None**, **Fit**, **Stretch** or **Zoom**.
- **Event Color** - The color the event shows on your calendar, so you can tell events apart at a glance. It does not change anything on your screens.

Click **Save**. Your event appears on the calendar. Add as many events as you need.

|  |
| --- |
| **NOTE** |
| **Save** stays greyed out until you choose an asset or a playlist. |

### Make an Event Repeat

Click the **Repeat** field in the event window. It starts on **Does not repeat**. Choose how often the event repeats. The choices follow the start date you picked, for example:

- **Daily**
- **Weekly on** a day, such as **Weekly on Thursday**
- **Monthly on the first** day, such as **Monthly on the first Thursday**, or on a date, such as **Monthly on the 3rd**
- **Monthly on end of month**
- **Every weekday (Monday to Friday)**
- **Every Weekend**
- **Custom…**

For any other pattern, such as every other day or every second Monday, click **Custom…**. In **Custom Recurrence**, set:

- **Repeat** - **Daily**, **Weekly**, **Monthly** or **Yearly**.
- **Every** - How many days, weeks, months or years between repeats.
- **Ends** - **Never**, **On** a date, or **After** a number of occurrences.

The **Preview** line spells out the pattern in words. Click **Done**, then click **Save** in the event window.

---

## Manage Your Schedule

### Edit, Move or Delete an Event

Click any event on the calendar to open it in **Edit Event**. Change what you need and click **Save**, or click **Delete** to remove the event.

You can also drag an event to a new time, or drag its edge to make it longer or shorter.

When you change or delete an event that repeats, OptiSigns asks whether the change applies to **This event only** or to **All events** in the series.

### Change the Calendar View

Use the view menu above the calendar to switch between **Month**, **Week** and **Day**. Click **Today** to jump back to the current date, and use the arrows to move forward or back.

### Duplicate, Move or Delete a Schedule

Click **More actions** (the three dots) at the right of the toolbar. From here you can:

- **Schedule options** - Choose the schedule's default content. See [Set What Plays Between Events](#SetWhatPlaysBetweenEvents).
- **Move to folder** - Move the schedule into one of your folders.
- **Duplicate schedule** - Make a copy you can change without touching the original.
- **Move to Trash** - Delete the schedule. You can restore it from **Trash** for 30 days.

When you choose **Move to folder**, pick a folder (or click **New Folder**), then click the **Move to** button.

To move or delete several schedules at once, tick them in the schedule list, then use **Move to** or **Move to Trash** in the bar that appears.

### Set What Plays Between Events

If nothing is scheduled at a given moment, the screen shows its schedule's default content. With no default content, the screen goes black.

To set it for one schedule, click **More actions**, then **Schedule options**. Choose:

- **None** - Nothing plays between events.
- **Use Account Default** - Plays your account-wide default content (below).
- **Asset** or **Playlist** - Plays the asset or playlist you pick.

Click **Save**.

To set the account-wide default, click **Global default settings** (the wrench icon) next to the schedule search.

In **Global Default Content**, choose **None**, **Asset** or **Playlist**, then click **Save**. Schedules set to **Use Account Default** play it. For more detail, see [Assign Default Content for Schedules](https://support.optisigns.com/hc/en-us/articles/360040943374).

---

## Assign a Schedule to Your Screens

There are two ways to put a schedule on your screens. Either way, the screen plays the schedule until you assign it something else.

### Push It From the Schedule

Open the schedule and click **Push To Screens** in the toolbar.

Under **Screens**, pick the screens that should play this schedule. Leave **Push Now** selected to send it straight away, then click **Push**.

### Set It on the Screen

Click **Screens** in the top navigation bar, then click **Edit** on the screen. In **Content Type**, choose **Schedule**.

In **Selected Schedule**, pick your schedule, then click **Save**.

|  |
| --- |
| **TIP** |
| Schedules decide what content plays. To turn a screen on and off, or change its volume or input on a timetable, see [How To Create and Use Operational Schedules (HDMI-CEC, RS-232)](https://support.optisigns.com/hc/en-us/articles/28598173096723). |

---

## Overlaps and Time Zones

### Overlapping Events

When you save an event that overlaps another, OptiSigns shows an **Event Overlap** warning listing the events it collides with. Click **Adjust Times** to go back and change the times, or **Save Anyway** to keep the overlap. If you keep it, the most recently updated event plays during the overlapping time.

### Time Zones

Event times are clock times, not tied to the time zone of the computer you schedule from. Each screen plays the schedule in its own local time. For example, an event set for 10 AM to 11 AM plays from 10 AM to 11 AM Eastern on a screen in New York, and from 10 AM to 11 AM Pacific on a screen in Los Angeles. One schedule can therefore serve screens in several time zones.

### Other Ways to Time Your Content

- To make a single asset start or stop playing on a date, see [How to Set an Asset to Live or Expire at a Specific Time](https://support.optisigns.com/hc/en-us/articles/360042736794).
- To play some items of a playlist only at certain times, see [How to Control and Schedule Playlist Items](https://support.optisigns.com/hc/en-us/articles/20062273670163).

---

## Troubleshooting and FAQ

Here are a few of the more common questions our customers have when using schedules, and how to solve them.

#### Why does my screen go black between events?

The schedule has no default content. Set it in **Schedule options**, or set an account-wide default with **Global default settings**. See [Set What Plays Between Events](#SetWhatPlaysBetweenEvents).

#### Why is Save greyed out in the event window?

Choose an asset or a playlist first. If you see "End time must be after start time", move the end later than the start.

#### Why can't I create a schedule?

You can only create schedules and folders from **Home** in the schedule list, not from **Shared**, **Favorites** or **Trash**. Without permission to edit schedules, the create and edit buttons are unavailable; ask your account admin.

#### What if two events overlap?

The most recently updated event plays during the overlap. To avoid surprises, adjust the times when the **Event Overlap** warning appears.

#### Can I restore a schedule I deleted?

Yes, for 30 days. Open **Trash** in the schedule list and restore it from there.

#### Can I manage schedules for several locations in one place?

Yes. All your schedules live on the **Schedules** page, and each screen plays its schedule in its own local time, so one schedule can serve screens in different time zones.

---

## Contact Support

Visit the [OptiSigns Help Center](https://support.optisigns.com/hc/en-us) or contact [support@optisigns.com](mailto:support@optisigns.com) for additional help with schedules.

---

## Related Articles

- [Assign Default Content for Schedules](https://support.optisigns.com/hc/en-us/articles/360040943374)
- [How to set an asset to Live or Expire at specific time](https://support.optisigns.com/hc/en-us/articles/360042736794)
- [How to Create & Use Playlists](https://support.optisigns.com/hc/en-us/articles/28295104605843)
- [How To Create and Use Operational Schedules (HDMI-CEC, RS-232)](https://support.optisigns.com/hc/en-us/articles/28598173096723)
- [How to Control and Schedule Playlist Items](https://support.optisigns.com/hc/en-us/articles/20062273670163)

Article URL: https://support.optisigns.com/hc/en-us/articles/360016981853-Creating-and-Using-Schedules-with-OptiSigns
