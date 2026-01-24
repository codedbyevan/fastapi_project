from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select

@asynccontextmanager
async def life_span(app: FastAPI):
  await create_db_and_tables()
  yield

app = FastAPI(lifespan=life_span)

@app.post('/upload')
async def upload_file(
  file: UploadFile = File(...),
  caption: str = Form(""),
  session: AsyncSession = Depends(get_async_session)
):
  post = Post(
    caption=caption,
    url="dummyurl",
    file_type="photo",
    file_name="dummy name"
  )
  session.add(post)
  await session.commit()
  await session.refresh(post)
  return post

@app.get('/feed')
async def get_feed(
  session: AsyncSession = Depends(get_async_session)
) :
  results = await session.execute(select(Post).order_by(Post.created_at.desc()))
  posts = [row[0] for row in results]
  
  post_data = []
  for post in posts:
    post_data.append(
      {
        "id": str(post.id),
        "caption": post.caption,
        "url": post.url,
        "file_type": post.file_type,
        "file_name": post.file_name,
        "created_at": post.created_at.isoformat()
      }
    )
    
  return {"posts": post_data}
