"""
Gemini AI Analyzer
Uses Google's Gemini API for survey analysis
"""
import json
import time
from pathlib import Path
from typing import Dict, List, Optional

import google.generativeai as genai
from loguru import logger

from config import settings


class GeminiAnalyzer:
    """Analyzes survey data using Google Gemini API"""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize Gemini analyzer

        Args:
            api_key: Google Gemini API key (optional, uses settings if not provided)
            model: Model to use (optional, uses settings if not provided)
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model or settings.gemini_model

        # Configure Gemini
        genai.configure(api_key=self.api_key)

        # Initialize model
        self.model = genai.GenerativeModel(self.model_name)

        # Load prompt templates
        self.prompts_dir = settings.BASE_DIR / "config" / "prompts"
        self.prompts = self._load_prompts()

        logger.info(f"GeminiAnalyzer initialized with model: {self.model_name}")

    def _load_prompts(self) -> Dict[str, str]:
        """Load prompt templates from files"""
        prompts = {}
        prompt_files = {
            "sentiment": "sentiment_analysis.txt",
            "topics": "topic_extraction.txt",
            "insights": "insight_generation.txt",
            "summary": "report_summary.txt",
        }

        for key, filename in prompt_files.items():
            file_path = self.prompts_dir / filename
            if file_path.exists():
                prompts[key] = file_path.read_text(encoding="utf-8")
                logger.debug(f"Loaded prompt template: {filename}")
            else:
                logger.warning(f"Prompt template not found: {filename}")

        return prompts

    def _call_gemini(
        self, prompt: str, max_retries: int = 3, retry_delay: float = 2.0
    ) -> str:
        """
        Call Gemini API with retry logic

        Args:
            prompt: Prompt text
            max_retries: Maximum number of retries
            retry_delay: Delay between retries in seconds

        Returns:
            Response text
        """
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        max_output_tokens=settings.max_tokens,
                        temperature=0.7,
                    ),
                )

                if response.text:
                    return response.text.strip()
                else:
                    logger.warning(f"Empty response from Gemini (attempt {attempt + 1})")

            except Exception as e:
                logger.error(f"Gemini API error (attempt {attempt + 1}): {e}")

                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    raise

        raise Exception("Failed to get response from Gemini after retries")

    def _parse_json_response(self, response: str) -> Dict:
        """
        Parse JSON from Gemini response

        Args:
            response: Raw response text

        Returns:
            Parsed JSON dict
        """
        try:
            # Try to parse entire response as JSON
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            import re

            json_match = re.search(r"```json\s*(.*?)\s*```", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))

            # Try to find JSON object in response
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))

            raise ValueError(f"Could not parse JSON from response: {response[:200]}...")

    def analyze_sentiment(self, feedback: str, language: str) -> Dict:
        """
        Analyze sentiment of a single feedback

        Args:
            feedback: Feedback text
            language: Language code ('en', 'ja', 'zh')

        Returns:
            Sentiment analysis result
        """
        if not feedback or not feedback.strip():
            return {
                "sentiment": "neutral",
                "confidence": 0.0,
                "key_points": [],
                "emotions": [],
                "issues": [],
                "praise": [],
            }

        prompt = self.prompts["sentiment"].format(language=language, feedback=feedback)

        try:
            response = self._call_gemini(prompt)
            result = self._parse_json_response(response)
            logger.debug(f"Sentiment analysis complete for feedback: {feedback[:50]}...")
            return result

        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {
                "sentiment": "neutral",
                "confidence": 0.0,
                "key_points": [],
                "emotions": [],
                "issues": [],
                "praise": [],
                "error": str(e),
            }

    def analyze_batch_sentiments(
        self, feedbacks: List[Dict], batch_size: int = 10
    ) -> List[Dict]:
        """
        Analyze sentiments for multiple feedbacks

        Args:
            feedbacks: List of feedback dicts with 'feedback' and 'language' keys
            batch_size: Number of feedbacks to process at once

        Returns:
            List of sentiment analysis results
        """
        results = []

        for i in range(0, len(feedbacks), batch_size):
            batch = feedbacks[i : i + batch_size]
            logger.info(f"Analyzing batch {i//batch_size + 1} ({len(batch)} feedbacks)")

            for item in batch:
                result = self.analyze_sentiment(
                    item.get("feedback", ""), item.get("language", "en")
                )
                results.append(result)

                # Small delay to avoid rate limiting
                time.sleep(0.5)

        return results

    def extract_topics(self, feedbacks: List[str]) -> Dict:
        """
        Extract main topics from all feedbacks

        Args:
            feedbacks: List of feedback texts

        Returns:
            Topic extraction result
        """
        if not feedbacks:
            return {"main_topics": [], "common_issues": [], "common_praise": []}

        # Combine feedbacks (limit to avoid token limits)
        combined_feedbacks = "\n\n".join(
            [f"{i+1}. {fb[:200]}" for i, fb in enumerate(feedbacks[:50])]
        )

        prompt = self.prompts["topics"].format(
            total_count=len(feedbacks), feedbacks=combined_feedbacks
        )

        try:
            response = self._call_gemini(prompt)
            result = self._parse_json_response(response)
            logger.info(f"Topic extraction complete for {len(feedbacks)} feedbacks")
            return result

        except Exception as e:
            logger.error(f"Error extracting topics: {e}")
            return {
                "main_topics": [],
                "common_issues": [],
                "common_praise": [],
                "error": str(e),
            }

    def generate_insights(self, analysis_data: Dict) -> Dict:
        """
        Generate insights from analysis data

        Args:
            analysis_data: Prepared analysis data

        Returns:
            Insights and recommendations
        """
        stats = analysis_data.get("statistics", {})
        categorized = analysis_data.get("categorized_feedback", {})

        prompt = self.prompts["insights"].format(
            total_responses=stats.get("total_responses", 0),
            avg_satisfaction=stats.get("avg_satisfaction", 0),
            recommendation_rate=stats.get("recommendation_rate", 0),
            language_distribution=json.dumps(
                stats.get("language_distribution", {}), ensure_ascii=False
            ),
            top_countries=json.dumps(
                list(stats.get("country_distribution", {}).keys())[:5],
                ensure_ascii=False,
            ),
            positive_count=len(categorized.get("positive", [])),
            negative_count=len(categorized.get("negative", [])),
            neutral_count=len(categorized.get("neutral", [])),
            main_topics="(주제 분석 필요)",
            common_issues="(분석 필요)",
            common_praise="(분석 필요)",
        )

        try:
            response = self._call_gemini(prompt)
            result = self._parse_json_response(response)
            logger.info("Insights generation complete")
            return result

        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return {
                "executive_summary": "분석 중 오류 발생",
                "key_findings": [],
                "strengths": [],
                "weaknesses": [],
                "opportunities": [],
                "action_items": [],
                "language_insights": {},
                "error": str(e),
            }

    def create_summary(self, year: int, month: int, analysis_data: Dict) -> Dict:
        """
        Create monthly summary report

        Args:
            year: Year
            month: Month
            analysis_data: Complete analysis data

        Returns:
            Summary report
        """
        prompt = self.prompts["summary"].format(
            year=year,
            month=month,
            analysis_data=json.dumps(analysis_data, ensure_ascii=False, indent=2),
        )

        try:
            response = self._call_gemini(prompt)
            result = self._parse_json_response(response)
            logger.info(f"Monthly summary complete for {year}-{month:02d}")
            return result

        except Exception as e:
            logger.error(f"Error creating summary: {e}")
            return {
                "report_title": f"{year}년 {month}월 고객만족도 분석 보고서",
                "executive_summary": "보고서 생성 중 오류 발생",
                "key_metrics": {},
                "highlights": [],
                "concerns": [],
                "monthly_trend": "",
                "recommendations": [],
                "customer_voice": {},
                "error": str(e),
            }

    def analyze_all(self, prepared_data: Dict, year: int, month: int) -> Dict:
        """
        Run complete analysis pipeline

        Args:
            prepared_data: Data prepared by DataProcessor
            year: Year
            month: Month

        Returns:
            Complete analysis results
        """
        logger.info("Starting complete AI analysis...")

        results = {
            "year": year,
            "month": month,
            "statistics": prepared_data.get("statistics", {}),
        }

        # 1. Sentiment analysis for feedbacks
        logger.info("1/4: Analyzing sentiments...")
        all_feedback = prepared_data.get("all_feedback", [])
        if all_feedback:
            sentiments = self.analyze_batch_sentiments(all_feedback[:50])  # Limit for cost
            results["sentiment_analysis"] = sentiments

        # 2. Extract topics
        logger.info("2/4: Extracting topics...")
        feedback_texts = [f.get("feedback", "") for f in all_feedback if f.get("feedback")]
        if feedback_texts:
            topics = self.extract_topics(feedback_texts[:50])  # Limit for cost
            results["topics"] = topics

        # 3. Generate insights
        logger.info("3/4: Generating insights...")
        insights = self.generate_insights(prepared_data)
        results["insights"] = insights

        # 4. Create summary
        logger.info("4/4: Creating summary report...")
        summary = self.create_summary(year, month, results)
        results["summary"] = summary

        logger.info("Complete AI analysis finished!")
        return results
