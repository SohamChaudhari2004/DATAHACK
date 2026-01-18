"""
AI Insights Service
Mistral-powered natural language insights and recommendations using Multi-Agent System
"""
import os
import sys
from typing import Dict, List, Any, Optional
import logging

# Ensure all backend modules are accessible
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.services.data_loader import get_data_loader
from app.services.analytics_service import get_analytics_service
from app.services.agent_system import get_agent_system

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered insights using Mistral and LangChain Agents"""
    
    def __init__(self):
        self.data_loader = get_data_loader()
        self.analytics_service = get_analytics_service()
        self.llm = None
        self._initialized = False
    
    def _initialize_llm(self):
        """Initialize the Mistral LLM (lazy loading)"""
        if self._initialized:
            return
        
        # Read API key from config
        from app.config import get_settings
        settings = get_settings()
        api_key = settings.MISTRAL_API_KEY
        
        if api_key:
            try:
                from langchain_mistralai import ChatMistralAI
                self.llm = ChatMistralAI(
                    model="mistral-large-latest",
                    mistral_api_key=api_key,
                    temperature=0.3
                )
                self._initialized = True
                logger.info("Mistral LLM initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Mistral LLM: {e}")
                self.llm = None
        else:
            logger.warning("No MISTRAL_API_KEY found in config, AI features will use rule-based fallback")
    
    def _get_data_summary(self) -> str:
        """Generate a summary of the data for context"""
        try:
            kpis = self.analytics_service.get_dashboard_kpis()
            summary_stats = self.analytics_service.get_summary_stats()
            
            summary = f"""
            Aadhaar Data Summary:
            - Total Enrollments: {kpis['total_enrollments']:,}
            - Total Biometric Verifications: {kpis['total_biometric_verifications']:,}
            - Total Demographic Verifications: {kpis['total_demographic_verifications']:,}
            - States Covered: {kpis['total_states']}
            - Districts Covered: {kpis['total_districts']}
            - Date Range: {kpis['date_range']['start']} to {kpis['date_range']['end']}
            - Average Daily Enrollments: {kpis['avg_daily_enrollments']:,}
            
            Enrollment by Age Group:
            - Age 0-5: {summary_stats['enrollment_by_age']['age_0_5']:,}
            - Age 5-17: {summary_stats['enrollment_by_age']['age_5_17']:,}
            - Age 18+: {summary_stats['enrollment_by_age']['age_18_plus']:,}
            
            Top 5 States: {', '.join([s['state'] for s in summary_stats['top_states']])}
            Bottom 5 States: {', '.join([s['state'] for s in summary_stats['bottom_states']])}
            """
            return summary
        except Exception as e:
            logger.error(f"Error generating data summary: {e}")
            return "Unable to generate data summary"
    
    async def query_insights(self, question: str, context: Optional[str] = None, agent_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Answer a natural language question about the data using the multi-agent system
        
        Args:
            question: The user's question
            context: Optional additional context
            agent_type: Optional specific agent to use (data_scientist, policy_analyst, geographic_analyst, forecaster)
        """
        # Try to use the agent system first
        agent_system = get_agent_system()
        
        if agent_system.initialize():
            try:
                # Build full query with context
                full_query = question
                if context:
                    full_query = f"Context: {context}\n\nQuestion: {question}"
                
                result = await agent_system.query(full_query, agent_type)
                
                if result["success"]:
                    return {
                        "insight": result["response"],
                        "confidence": 0.90,
                        "sources": ["Aadhaar enrollment data", "Biometric verification data", "Demographic verification data"],
                        "recommendations": self._extract_recommendations(result["response"]),
                        "agent_used": result["agent"],
                        "tools_used": result["tools_used"]
                    }
            except Exception as e:
                logger.error(f"Agent query failed: {e}")
        
        # Fallback to direct LLM if agent fails
        self._initialize_llm()
        
        if self.llm:
            try:
                from langchain_core.messages import HumanMessage, SystemMessage
                
                data_summary = self._get_data_summary()
                
                system_prompt = """You are an expert data analyst helping government officials understand Aadhaar enrollment and verification data. 
                Your role is to provide clear, actionable insights about digital inclusion, equity gaps, and policy recommendations.
                Always be specific with numbers and provide context for your findings.
                Focus on societal impact and vulnerable populations."""
                
                user_prompt = f"""
                Based on the following Aadhaar data summary:
                {data_summary}
                
                {f'Additional context: {context}' if context else ''}
                
                Question: {question}
                
                Please provide a detailed, data-driven answer with specific insights and recommendations if applicable.
                """
                
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt)
                ]
                
                response = await self.llm.ainvoke(messages)
                
                return {
                    "insight": response.content,
                    "confidence": 0.85,
                    "sources": ["Aadhaar enrollment data", "Biometric verification data", "Demographic verification data"],
                    "recommendations": self._extract_recommendations(response.content),
                    "agent_used": "Direct LLM",
                    "tools_used": []
                }
            except Exception as e:
                logger.error(f"LLM query failed: {e}")
                return self._fallback_query_response(question)
        else:
            return self._fallback_query_response(question)
    
    def _fallback_query_response(self, question: str) -> Dict[str, Any]:
        """Provide rule-based response when LLM is not available"""
        question_lower = question.lower()
        
        kpis = self.analytics_service.get_dashboard_kpis()
        
        if "total" in question_lower or "how many" in question_lower:
            insight = f"Based on the available data, there are {kpis['total_enrollments']:,} total enrollments across {kpis['total_states']} states and {kpis['total_districts']} districts."
        elif "daily" in question_lower or "average" in question_lower:
            insight = f"The average daily enrollment is approximately {kpis['avg_daily_enrollments']:,.0f} enrollments per day."
        elif "state" in question_lower:
            summary = self.analytics_service.get_summary_stats()
            top_states = [s['state'] for s in summary['top_states'][:3]]
            insight = f"The top performing states by enrollment are: {', '.join(top_states)}."
        elif "age" in question_lower:
            summary = self.analytics_service.get_summary_stats()
            insight = f"Age distribution: 0-5 years: {summary['enrollment_by_age']['age_0_5']:,}, 5-17 years: {summary['enrollment_by_age']['age_5_17']:,}, 18+ years: {summary['enrollment_by_age']['age_18_plus']:,}."
        elif "vulnerable" in question_lower or "at-risk" in question_lower:
            vuln = self.analytics_service.get_vulnerability_index(top_n=5)
            districts = [f"{d['district']} ({d['state']})" for d in vuln['top_vulnerable_districts']]
            insight = f"The most vulnerable districts are: {', '.join(districts)}."
        elif "divide" in question_lower or "gap" in question_lower:
            divide = self.analytics_service.get_digital_divide_analysis()
            direction = "urban" if divide['national_gap_percentage'] > 0 else "rural"
            insight = f"The national digital divide shows {direction} areas leading by {abs(divide['national_gap_percentage']):.1f}%."
        else:
            insight = f"The Aadhaar data shows {kpis['total_enrollments']:,} enrollments across {kpis['total_states']} states. For more specific analysis, please ask about total enrollments, daily trends, top states, age distribution, vulnerable districts, or digital divide."
        
        return {
            "insight": insight,
            "confidence": 0.7,
            "sources": ["Aadhaar enrollment data"],
            "recommendations": [],
            "agent_used": "Rule-based Fallback",
            "tools_used": []
        }
    
    def _extract_recommendations(self, text: str) -> List[str]:
        """Extract recommendations from LLM response"""
        recommendations = []
        
        # Simple extraction based on common patterns
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if any(marker in line.lower() for marker in ['recommend', 'should', 'suggest', 'consider', 'action:']):
                # Clean up the line
                line = line.lstrip('- •*123456789.')
                if len(line) > 20:
                    recommendations.append(line.strip())
        
        return recommendations[:5]  # Limit to top 5
    
    def generate_auto_insights(self) -> Dict[str, Any]:
        """Generate automatic insights from the data"""
        try:
            kpis = self.analytics_service.get_dashboard_kpis()
            summary = self.analytics_service.get_summary_stats()
            digital_divide = self.analytics_service.get_digital_divide_analysis()
            vulnerability = self.analytics_service.get_vulnerability_index(top_n=5)
            
            key_findings = []
            trends = []
            recommendations = []
            
            # Finding 1: Total coverage
            key_findings.append(
                f"Total of {kpis['total_enrollments']:,} Aadhaar enrollments recorded across {kpis['total_states']} states and {kpis['total_districts']} districts."
            )
            
            # Finding 2: Age distribution
            total = sum(summary['enrollment_by_age'].values())
            if total > 0:
                adult_pct = (summary['enrollment_by_age']['age_18_plus'] / total) * 100
                key_findings.append(
                    f"Adults (18+) constitute {adult_pct:.1f}% of total enrollments, indicating mature population coverage."
                )
            
            # Finding 3: Digital divide
            if digital_divide['national_gap_percentage'] != 0:
                gap_direction = "higher in urban" if digital_divide['national_gap_percentage'] > 0 else "higher in rural"
                key_findings.append(
                    f"Digital divide analysis shows enrollment is {abs(digital_divide['national_gap_percentage']):.1f}% {gap_direction} areas nationally."
                )
            
            # Trends
            if summary['top_states']:
                top_3 = [s['state'] for s in summary['top_states'][:3]]
                trends.append(f"Top performing states: {', '.join(top_3)}")
            
            if summary['bottom_states']:
                bottom_3 = [s['state'] for s in summary['bottom_states'][:3]]
                trends.append(f"States requiring attention: {', '.join(bottom_3)}")
            
            # Vulnerability trend
            if vulnerability['top_vulnerable_districts']:
                vuln_states = set(d['state'] for d in vulnerability['top_vulnerable_districts'][:3])
                trends.append(f"Vulnerable districts concentrated in: {', '.join(vuln_states)}")
            
            # Recommendations (data-driven)
            if vulnerability['top_vulnerable_districts']:
                top_vuln = vulnerability['top_vulnerable_districts'][0]
                recommendations.append(f"Prioritize mobile enrollment camps in {top_vuln['district']} ({top_vuln['state']}) - highest vulnerability score.")
            
            if summary['bottom_states']:
                bottom = summary['bottom_states'][0]
                recommendations.append(f"Focus immediate intervention in {bottom['state']} with only {bottom['total']:,} enrollments.")
            
            if digital_divide['least_equitable_states']:
                least_eq = digital_divide['least_equitable_states'][0]
                recommendations.append(f"Address digital divide in {least_eq} - widest gap between urban and rural enrollment.")
            
            if summary['top_states']:
                top = summary['top_states'][0]
                recommendations.append(f"Replicate successful strategies from {top['state']} ({top['total']:,} enrollments) to underperforming regions.")
            
            total = sum(summary['enrollment_by_age'].values())
            if total > 0:
                child_pct = (summary['enrollment_by_age']['age_0_5'] / total) * 100
                recommendations.append(f"Increase child enrollment focus - currently only {child_pct:.1f}% of total registrations.")

            
            # Executive summary
            executive_summary = f"""
            The Aadhaar enrollment system has recorded {kpis['total_enrollments']:,} enrollments across India, 
            with an average of {kpis['avg_daily_enrollments']:,.0f} daily enrollments. The data covers {kpis['total_states']} states 
            and {kpis['total_districts']} districts. Key areas of focus include addressing the urban-rural digital divide 
            and prioritizing vulnerable districts that show lower enrollment rates. Adult enrollment (18+) represents 
            the majority of registrations, with children's enrollment requiring continued attention.
            """.strip().replace('\n', ' ')
            
            return {
                "key_findings": key_findings,
                "trends": trends,
                "recommendations": recommendations,
                "executive_summary": executive_summary
            }
        
        except Exception as e:
            logger.error(f"Error generating auto insights: {e}")
            return {
                "key_findings": ["Unable to generate insights due to data processing error"],
                "trends": [],
                "recommendations": ["Please ensure data is loaded correctly"],
                "executive_summary": "Auto-generation of insights encountered an error."
            }
    
    def get_policy_recommendations(self) -> List[Dict[str, Any]]:
        """Generate policy recommendations based on data analysis"""
        try:
            vulnerability = self.analytics_service.get_vulnerability_index(top_n=10)
            digital_divide = self.analytics_service.get_digital_divide_analysis()
            summary = self.analytics_service.get_summary_stats()
            age_dist = self.analytics_service.get_age_distribution()
            
            recommendations = []
            
            # Recommendation 1: Vulnerable districts (data-driven)
            if vulnerability['top_vulnerable_districts']:
                top_vuln = vulnerability['top_vulnerable_districts'][:3]
                districts_list = ', '.join([f"{d['district']} ({d['state']})" for d in top_vuln])
                avg_vuln_score = sum(d['vulnerability_score'] for d in top_vuln) / len(top_vuln)
                recommendations.append({
                    "priority": "HIGH",
                    "category": "Digital Inclusion",
                    "title": "Deploy Mobile Enrollment Units",
                    "description": f"Set up mobile enrollment camps in the most vulnerable districts: {districts_list}. Average vulnerability score: {avg_vuln_score:.2f}",
                    "expected_impact": f"Target {len(vulnerability['top_vulnerable_districts'])} underserved districts",
                    "timeline": "3-6 months"
                })
            
            # Recommendation 2: Digital divide (data-driven)
            if digital_divide['least_equitable_states']:
                inequitable = digital_divide['least_equitable_states'][:3]
                gap_pct = abs(digital_divide['national_gap_percentage'])
                gap_direction = "urban" if digital_divide['national_gap_percentage'] > 0 else "rural"
                recommendations.append({
                    "priority": "HIGH",
                    "category": "Equity",
                    "title": "Address Urban-Rural Gap",
                    "description": f"Focus {gap_direction} outreach programs in: {', '.join(inequitable)}. National gap: {gap_pct:.1f}%",
                    "expected_impact": f"Reduce {gap_pct:.1f}% digital divide gap",
                    "timeline": "6-12 months"
                })
            
            # Recommendation 3: Age-specific (data-driven)
            if age_dist and 'national_totals' in age_dist:
                totals = age_dist['national_totals']
                total_all = totals.get('total', 1)
                age_0_5 = totals.get('age_0_5', 0)
                age_0_5_pct = (age_0_5 / total_all * 100) if total_all > 0 else 0
                
                recommendations.append({
                    "priority": "MEDIUM",
                    "category": "Vulnerable Populations",
                    "title": "Child Enrollment Initiative",
                    "description": f"Partner with schools and hospitals for age 0-5 enrollment. Current 0-5 enrollment: {age_0_5:,} ({age_0_5_pct:.1f}% of total)",
                    "expected_impact": f"Increase 0-5 age group from {age_0_5:,} enrollments",
                    "timeline": "12 months"
                })
            
            # Recommendation 4: Low-performing states (data-driven)
            if summary['bottom_states']:
                bottom_states = [s['state'] for s in summary['bottom_states'][:3]]
                bottom_totals = sum(s['total'] for s in summary['bottom_states'][:3])
                recommendations.append({
                    "priority": "MEDIUM",
                    "category": "Infrastructure",
                    "title": "Expand Enrollment Centers",
                    "description": f"Increase enrollment capacity in underperforming states: {', '.join(bottom_states)}. Combined enrollment: {bottom_totals:,}",
                    "expected_impact": f"Boost enrollment in {len(summary['bottom_states'])} low-performing states",
                    "timeline": "6-12 months"
                })
            
            # Recommendation 5: Based on top performers (data-driven)
            if summary['top_states']:
                top_states = [s['state'] for s in summary['top_states'][:3]]
                top_avg = sum(s['total'] for s in summary['top_states'][:3]) / 3
                recommendations.append({
                    "priority": "LOW",
                    "category": "Best Practices",
                    "title": "Replicate Success Models",
                    "description": f"Study and replicate enrollment strategies from top performers: {', '.join(top_states)} (avg: {top_avg:,.0f} enrollments each)",
                    "expected_impact": "Apply proven strategies across all states",
                    "timeline": "3 months"
                })
            
            return recommendations
        
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return []
    
    def get_available_agents(self) -> List[Dict[str, str]]:
        """Get list of available AI agents"""
        agent_system = get_agent_system()
        return agent_system.get_available_agents()


# Singleton instance
ai_service = AIService()


def get_ai_service() -> AIService:
    """Get AI service instance"""
    return ai_service
