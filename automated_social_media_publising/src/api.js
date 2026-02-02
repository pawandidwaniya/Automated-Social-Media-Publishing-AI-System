const BASE_URL = "http://localhost:8000";

export async function triggerPost(url)
{
  const res = await fetch(`${BASE_URL}/run/url`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url })
  });

  if (!res.ok)
  {
    throw new Error("Failed to trigger post");
  }

  return res.json();
}

export async function getTaskStatus(taskId)
{
  const res = await fetch(`${BASE_URL}/run/status/${taskId}`);
  if (!res.ok)
  {
    throw new Error("Failed to fetch task status");
  }
  return res.json();
}

export async function triggerReply(postId, userText, authorId = "simulation_user")
{
  const res = await fetch(`${BASE_URL}/run/reply`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      tweet_id: postId,
      user_text: userText,
      author_id: authorId
    })
  });

  if (!res.ok)
  {
    throw new Error("Failed to trigger reply");
  }

  return res.json();
}
