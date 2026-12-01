# P49 – Fitness Knowledge and Activity Coach

## Conversational Use Cases

The following use cases are identified to demonstrate the conversational workflow, validated tool calling and memory management.

| Scenario ID | Task Goal | User Input | Prior Context | Expected System Operation | Expected Response | Measurable Success Condition | Lessons |
|---|---|---|---|---|---|---|---|
| UC01 | Set fitness goal | Set my daily walking goal to 8000 steps. | No existing goal. | Identify intent, validate input and store the fitness goal in memory. | Your daily walking goal of 8000 steps has been saved. | Goal is stored with the correct target, unit and frequency. | L1–L3, L5 |
| UC02 | Record fitness activity | I walked 6000 steps today. | User has an existing fitness goal. | Identify activity details, validate input and store the activity in memory. | Your activity of 6000 steps has been recorded. | Activity is stored with the correct activity type, date and step count. | L1–L3, L5 |
| UC03 | Check fitness progress | How much of my goal have I completed? | Daily goal is 8000 steps and recorded activity is 6000 steps. | Retrieve the goal and activity from memory and invoke the goal progress calculation function. | You have completed 75% of your daily goal. | Calculated progress is 75% without asking the user to repeat the goal or activity. | L1–L5 |
| UC04 | View weekly activity summary | Summarize my activities for this week. | Weekly activity records containing a total of 42000 steps. | Retrieve weekly activity logs and invoke the validated weekly summary function. | You have recorded 42000 steps this week, with an average of 6000 steps per day. | Weekly total and daily average match the synthetic activity records. | L1–L5 |
| UC05 | Update fitness goal | Change my daily goal to 10000 steps. | Existing daily goal is 8000 steps and recorded activity is 6000 steps. | Retrieve and update the existing goal. Use the updated goal for subsequent progress calculations. | Your daily goal has been updated to 10000 steps. | Updated goal is stored, and a subsequent progress query returns 60%. | L1–L5 |

## Multi-turn Conversation Scenario

The following conversation demonstrates how the application retains and uses information from previous conversation turns.

| Turn | User Input | Expected Response | System Operation |
|---|---|---|---|
| 1 | Set my daily walking goal to 8000 steps. | Your daily walking goal has been saved. | Store goal in memory. |
| 2 | I walked 6000 steps today. | Your activity has been recorded. | Store activity in memory. |
| 3 | How much of my goal have I completed? | You have completed 75% of your daily goal. | Retrieve goal and activity, and invoke the progress calculation function. |
| 4 | Change my goal to 10000 steps. | Your daily goal has been updated. | Update the existing goal in memory. |
| 5 | What is my progress now? | You have completed 60% of your daily goal. | Retrieve the updated goal and existing activity, and recalculate progress. |