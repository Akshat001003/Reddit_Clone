# User Stories

## Overview
The following user stories are designed to cover the core functionality of a Reddit-like platform. These features are prioritized based on feasibility within a two-week development timeline while ensuring a functional and scalable system.

---

## 1. Authentication

### User Registration
**As a user**, I want to create an account  
**So that** I can access platform features.

**Acceptance Criteria:**
- User can register using username, email, and password
- Validation for unique username and email
- Password is securely stored

---

### User Login
**As a user**, I want to log in to my account  
**So that** I can interact with the platform.

**Acceptance Criteria:**
- User can log in using credentials
- Authentication errors are handled properly
- Session is maintained securely

---

## 2. Subreddit Management

### Create Subreddit
**As a user**, I want to create a subreddit  
**So that** I can build a community around a topic.

**Acceptance Criteria:**
- User can create a subreddit with name and description
- Subreddit name must be unique
- Creator is assigned as owner

---

### Join Subreddit
**As a user**, I want to join a subreddit  
**So that** I can access its content.

**Acceptance Criteria:**
- User can join/leave subreddit
- Membership is stored in database
- Access control can be applied if needed

---

## 3. Post Management

### Create Post
**As a user**, I want to create a post  
**So that** I can share content with others.

**Acceptance Criteria:**
- User can create text-based posts
- Post is associated with a subreddit
- Post is visible in subreddit feed

---

### View Posts
**As a user**, I want to view posts  
**So that** I can browse content.

**Acceptance Criteria:**
- Posts are displayed in a feed
- Sorted by creation time (basic sorting)
- Includes post title, content, and author

---

## 4. Comment System

### Add Comment
**As a user**, I want to comment on a post  
**So that** I can participate in discussions.

**Acceptance Criteria:**
- User can add a comment to a post
- Comment is displayed under the post
- Comment includes author and timestamp

---

### Reply to Comment
**As a user**, I want to reply to comments  
**So that** discussions can be threaded.

**Acceptance Criteria:**
- Support nested comments (basic level)
- Replies are linked to parent comments
- Display hierarchical structure

---

## 5. Voting System

### Vote on Post
**As a user**, I want to upvote or downvote a post  
**So that** I can express my opinion.

**Acceptance Criteria:**
- User can upvote/downvote once per post
- Vote updates post score
- Prevent duplicate voting

---

### Vote on Comment
**As a user**, I want to vote on comments  
**So that** useful replies are highlighted.

**Acceptance Criteria:**
- User can vote on comments
- Vote count updates dynamically
- One vote per user per comment

---

## 6. Notifications

### Receive Notifications
**As a user**, I want to receive notifications  
**So that** I am aware of interactions on my content.

**Acceptance Criteria:**
- Notification created when someone comments on a user’s post
- Notification stored in database
- User can view notifications

---

## 7. Basic Moderation

### Delete Post
**As a moderator or owner**, I want to delete inappropriate posts  
**So that** community guidelines are maintained.

**Acceptance Criteria:**
- Authorized user can delete posts
- Deleted posts are no longer visible
- Action is restricted to authorized roles

---

### Approve Join Requests (Optional for Private Subreddits)
**As a moderator**, I want to approve or reject join requests  
**So that** I can control community access.

**Acceptance Criteria:**
- Join requests can be approved/rejected
- Status is updated accordingly
- Only moderators can perform this action

---

## Summary

These user stories focus on delivering a Minimum Viable Product (MVP) that includes authentication, content creation, interaction (comments and votes), and basic moderation. The scope is intentionally limited to ensure completion within a two-week development cycle while maintaining core platform functionality.