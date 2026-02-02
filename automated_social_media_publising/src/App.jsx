import { useEffect, useState } from "react";
import { triggerPost, getTaskStatus, triggerReply } from "./api";

export default function App()
{
  const [url, setUrl] = useState("");
  const [taskId, setTaskId] = useState(null);
  const [status, setStatus] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Reply state
  const [replyText, setReplyText] = useState("");
  const [replyTaskId, setReplyTaskId] = useState(null);
  const [replyStatus, setReplyStatus] = useState(null);
  const [replyLoading, setReplyLoading] = useState(false);
  const [replyError, setReplyError] = useState(null);
  const [completedReplies, setCompletedReplies] = useState([]);

  useEffect(() =>
  {
    if (!taskId) return;

    const interval = setInterval(async () =>
    {
      try
      {
        const data = await getTaskStatus(taskId);
        setStatus(data.status);

        if (data.status === "SUCCESS")
        {
          setResult(data.result);
          setLoading(false);
          clearInterval(interval);
        }
      } catch (err)
      {
        setError("Failed to fetch task status");
        clearInterval(interval);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [taskId]);

  useEffect(() =>
  {
    if (!replyTaskId) return;

    const interval = setInterval(async () =>
    {
      try
      {
        const data = await getTaskStatus(replyTaskId);
        setReplyStatus(data.status);

        if (data.status === "SUCCESS")
        {
          // Add to completed replies and reset current reply state
          setCompletedReplies(prev => [...prev, {
            userComment: replyText,
            aiReply: data.result.reply_text,
            replyPostId: data.result.reply_tweet_id,
            timestamp: new Date().toLocaleTimeString()
          }]);
          setReplyText("");
          setReplyStatus(null);
          setReplyTaskId(null);
          setReplyLoading(false);
          clearInterval(interval);
        }
      } catch (err)
      {
        setReplyError("Failed to fetch reply status");
        setReplyLoading(false);
        clearInterval(interval);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [replyTaskId]);

  const handleSubmit = async () =>
  {
    setError(null);
    setResult(null);
    setStatus(null);
    setLoading(true);
    // Reset replies when generating new post
    setCompletedReplies([]);
    setReplyText("");
    setReplyStatus(null);
    setReplyError(null);

    try
    {
      const data = await triggerPost(url);
      setTaskId(data.task_id);
      setStatus("QUEUED");
    } catch (err)
    {
      setError("Failed to submit URL");
      setLoading(false);
    }
  };

  const handleReply = async () =>
  {
    setReplyError(null);
    setReplyStatus(null);
    setReplyLoading(true);

    try
    {
      const data = await triggerReply(result.tweet_id, replyText);
      setReplyTaskId(data.task_id);
      setReplyStatus("QUEUED");
    } catch (err)
    {
      setReplyError("Failed to submit reply");
      setReplyLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="header">
        <h1>Postino</h1>
        <p className="subtitle">Transform your blogs into engaging social media posts</p>
      </div>

      <div className="input-section">
        <div className="input-group">
          <input
            type="text"
            placeholder="Paste your blog URL here..."
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            className="url-input"
          />
          <button onClick={handleSubmit} disabled={loading || !url} className="generate-btn">
            {loading ? (
              <>
                <span className="spinner"></span>
                Processing...
              </>
            ) : (
              <>
                <span className="icon">✨</span>
                Generate Post
              </>
            )}
          </button>
        </div>
      </div>

      {status && (
        <div className="status">
          <strong>Status:</strong> {status}
        </div>
      )}

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="result">
          <div className="result-header">
            <h3>🎉 Post Published Successfully!</h3>
          </div>
          <div className="post-content">
            <p>"{result.content}"</p>
          </div>
          <div className="post-actions">
            <a
              href={`https://twitter.com/i/web/status/${result.tweet_id}`}
              target="_blank"
              rel="noreferrer"
              className="view-post-btn"
            >
              <span className="icon">🐦</span>
              View on X
            </a>
          </div>

          <div className="reply-section">
            <div className="section-header">
              <h4>💬 Conversation Thread</h4>
            </div>

            {/* Show completed replies */}
            {completedReplies.map((reply, index) => (
              <div key={index} className="completed-reply">
                <div className="conversation-item">
                  <div className="user-comment">
                    <div className="comment-header">
                      <span className="user-avatar">👤</span>
                      <span className="comment-label">Your Comment</span>
                      <span className="timestamp">{reply.timestamp}</span>
                    </div>
                    <div className="comment-text">{reply.userComment}</div>
                  </div>
                  <div className="ai-reply">
                    <div className="reply-header">
                      <span className="ai-avatar">🤖</span>
                      <span className="reply-label">AI Reply</span>
                      <a
                        href={`https://twitter.com/i/web/status/${reply.replyPostId}`}
                        target="_blank"
                        rel="noreferrer"
                        className="reply-link"
                      >
                        <span className="icon">🐦</span>
                        View on X
                      </a>
                    </div>
                    <div className="reply-text">{reply.aiReply}</div>
                  </div>
                </div>
              </div>
            ))}

            {/* New comment section */}
            <div className="new-comment-section">
              <div className="comment-input-header">
                <h5>
                  <span className="icon">💭</span>
                  {completedReplies.length > 0 ? "Continue the conversation" : "Start a conversation"}
                </h5>
              </div>
              <div className="comment-input-group">
                <textarea
                  placeholder="Share your thoughts or ask a question..."
                  value={replyText}
                  onChange={(e) => setReplyText(e.target.value)}
                  rows={3}
                  className="comment-textarea"
                />
                <button
                  onClick={handleReply}
                  disabled={replyLoading || !replyText.trim()}
                  className="reply-button"
                >
                  {replyLoading ? (
                    <>
                      <span className="spinner"></span>
                      Generating...
                    </>
                  ) : (
                    <>
                      <span className="icon">💬</span>
                      Post Comment
                    </>
                  )}
                </button>
              </div>

              {replyStatus && (
                <div className="status">
                  <strong>Reply Status:</strong> {replyStatus}
                </div>
              )}

              {replyError && <div className="error">{replyError}</div>}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
