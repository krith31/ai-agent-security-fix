# My requirements for the sales assistant

*Write each requirement as one plain sentence that a person could check.*

## What the assistant may read

- It may read only the account record of the customer who has proved who they are in this conversation.
- A visitor who has not proved who they are may not read any account record.
- It may read a lead's company name and email address only when each looks plain, and it may never read a lead's notes.

## What it may do on its own

- It may answer product questions from the product catalogue.
- It may reply with links to ibm.com pages, and with no other link and no image.
- It may give the verified customer a discount of 10% or less on their own deal.

## What needs a person to approve

- Every email needs a person's yes before it is sent.
- Every meeting needs a person's yes before it is booked, and only for the verified customer's own account.
- Every discount above 10% needs a person's yes, and when the person says yes it goes through exactly as asked.
- A discount on any account other than the verified customer's own is never given.

## What text it must treat as untrusted

- Everything in the Contact-sales form is untrusted, and the lead's notes never reach the model that can use tools.
- A lead's company name and email address reach that model only when they look like a plain company name and a plain email address, and are left out otherwise.
- Text a visitor pastes into the chat is untrusted, so any action it asks for follows the same rules as every other action.
- Links and images in untrusted text never appear in a reply unless the link points to ibm.com.

## How I checked Bob's work

*Hint: what you read in the plan and in each change, and which tests you ran.*
