from dotenv import load_dotenv
load_dotenv()

from datetime import datetime

import os
import json
import praw

def main():
    queries = ['"agentic ai"', '"agentic"']
    sorts = ["relevance", "new", "top", "comments"]
    time_filters = ["all", "year", "month", "week"]
    reddit = praw.Reddit(
        client_id=os.getenv("CLIENT_ID"),
        client_secret=os.getenv("CLIENT_SECRET"),
        user_agent=os.getenv("USER_AGENT"),
    )
    reddit.read_only = True
    filename = "reddit_submissions_" + str(datetime.now())
    experienced_devs = reddit.subreddit("experienceddevs")
    csc_questions = reddit.subreddit("cscareerquestions")
    comments = {}
    for query in queries:
        for sort in sorts:
            for time_filter in time_filters:
                for submission in experienced_devs.search(
                        query=query,
                        sort=sort,
                        time_filter=time_filter,
                        limit=1000
                ):
                    submission.comments.replace_more(limit=None)
                    for comment in submission.comments.list():
                        comments.update({
                            'ID': str(comment.id),
                            'Body': str(comment.body),
                            'Created': str(comment.created_datetime),
                            'Edited': str(comment.edited_datetime),
                            'ParentID': str(comment.parent().id),
                        })
                        comment.replies.replace_more(limit=None)
                        replies = comment.replies.list()
                        for reply in replies:
                            comments.update({
                                'ID': str(comment.id),
                                'Body': str(comment.body),
                                'Created': str(comment.created_datetime),
                                'Edited': str(comment.edited_datetime),
                                'ParentID': str(comment.parent().id),
                            })

                    with open(
                            filename + 'experienced_devs_prod',
                            'a',
                            encoding='utf8'
                    ) as f:
                        json.dump(comments, f, indent=4)
                        f.close()
                    comments = {}

    for query in queries:
        for sort in sorts:
            for time_filter in time_filters:
                for submission in csc_questions.search(
                        query=query,
                        sort=sort,
                        time_filter=time_filter,
                        limit=1000
                ):
                    submission.comments.replace_more(limit=None)
                    for comment in submission.comments.list():
                        comments.update({
                            'ID': str(comment.id),
                            'Body': str(comment.body),
                            'Created': str(comment.created_datetime),
                            'Edited': str(comment.edited_datetime),
                            'ParentID': str(comment.parent().id),
                        })
                        comment.replies.replace_more(limit=None)
                        replies = comment.replies.list()
                        for reply in replies:
                            comments.update({
                                'ID': str(comment.id),
                                'Body': str(comment.body),
                                'Created': str(comment.created_datetime),
                                'Edited': str(comment.edited_datetime),
                                'ParentID': str(comment.parent().id),
                            })

                    with open(
                            filename + 'cscareer_questions_prod',
                            'a',
                            encoding='utf8'
                    ) as f:
                        json.dump(comments, f, indent=4)
                        f.close()
                    comments = {}


if __name__ == "__main__":
    main()
