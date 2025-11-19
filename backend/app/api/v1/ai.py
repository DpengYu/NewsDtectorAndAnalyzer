from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_active_user
from app.models.user import User
from app.models.content_item import ContentItem
from app.models.ai_analysis import AIAnalysis
from app.schemas.ai_analysis import (
    AIAnalysis as AIAnalysisSchema,
    AIAnalysisCreate,
    AIAnalysisRequest,
    ViralScoreResponse,
)
from app.services.ai_service import AIService

router = APIRouter()


@router.post("/analyze/{content_id}", response_model=AIAnalysisSchema)
def analyze_content(
    *,
    db: Session = Depends(get_db),
    content_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Analyze content with AI for viral potential
    """
    # Check if content exists
    content = db.query(ContentItem).filter(ContentItem.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content item not found")

    # Check if analysis already exists
    existing_analysis = db.query(AIAnalysis).filter(
        AIAnalysis.content_id == content_id
    ).first()

    if existing_analysis:
        return existing_analysis

    # Create new analysis
    ai_service = AIService()
    try:
        analysis_data = ai_service.analyze_content(content)

        ai_analysis = AIAnalysis(
            content_id=content_id,
            score=analysis_data["score"],
            summary=analysis_data["summary"],
            reasons=analysis_data["reasons"],
            sentiment=analysis_data.get("sentiment"),
            engagement_prediction=analysis_data.get("engagement_prediction"),
            viral_keywords=analysis_data.get("viral_keywords", [])
        )

        db.add(ai_analysis)
        db.commit()
        db.refresh(ai_analysis)
        return ai_analysis

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {str(e)}"
        )


@router.get("/{content_id}", response_model=AIAnalysisSchema)
def get_ai_analysis(
    *,
    db: Session = Depends(get_db),
    content_id: int,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get AI analysis for a content item
    """
    analysis = db.query(AIAnalysis).filter(
        AIAnalysis.content_id == content_id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="AI analysis not found for this content"
        )

    return analysis


@router.get("/viral/trending")
def get_trending_content(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    limit: int = 10,
) -> Any:
    """
    Get trending content based on AI analysis scores
    """
    trending = db.query(AIAnalysis).filter(
        AIAnalysis.score >= 0.7  # High viral potential threshold
    ).order_by(AIAnalysis.score.desc()).limit(limit).all()

    results = []
    for analysis in trending:
        content_item = db.query(ContentItem).filter(
            ContentItem.id == analysis.content_id
        ).first()

        if content_item:
            results.append({
                "content_id": content_item.id,
                "title": content_item.title,
                "platform": content_item.platform,
                "url": content_item.url,
                "score": analysis.score,
                "summary": analysis.summary,
                "reasons": analysis.reasons,
                "created_at": analysis.created_at
            })

    return results


@router.post("/batch-analyze")
def batch_analyze(
    *,
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks,
    content_ids: List[int],
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Analyze multiple content items in background
    """
    # Validate content IDs
    valid_contents = db.query(ContentItem).filter(
        ContentItem.id.in_(content_ids)
    ).all()

    if len(valid_contents) != len(content_ids):
        raise HTTPException(
            status_code=400,
            detail="Some content IDs are invalid"
        )

    # Check for existing analyses
    existing_ids = [
        analysis.content_id for analysis in
        db.query(AIAnalysis).filter(
            AIAnalysis.content_id.in_(content_ids)
        ).all()
    ]

    # Filter out already analyzed content
    pending_content_ids = [
        content_id for content_id in content_ids
        if content_id not in existing_ids
    ]

    if not pending_content_ids:
        return {"message": "All content items already analyzed"}

    # Schedule background analysis
    background_tasks.add_task(
        batch_analyze_background,
        db,
        pending_content_ids
    )

    return {
        "message": f"Scheduled analysis for {len(pending_content_ids)} content items",
        "pending_count": len(pending_content_ids),
        "skipped_count": len(existing_ids)
    }


async def batch_analyze_background(db: Session, content_ids: List[int]):
    """Background task for batch analysis"""
    ai_service = AIService()

    for content_id in content_ids:
        try:
            content = db.query(ContentItem).filter(
                ContentItem.id == content_id
            ).first()

            if content:
                analysis_data = ai_service.analyze_content(content)

                ai_analysis = AIAnalysis(
                    content_id=content_id,
                    score=analysis_data["score"],
                    summary=analysis_data["summary"],
                    reasons=analysis_data["reasons"],
                    sentiment=analysis_data.get("sentiment"),
                    engagement_prediction=analysis_data.get("engagement_prediction"),
                    viral_keywords=analysis_data.get("viral_keywords", [])
                )

                db.add(ai_analysis)
                db.commit()

        except Exception as e:
            print(f"Failed to analyze content {content_id}: {str(e)}")
            continue