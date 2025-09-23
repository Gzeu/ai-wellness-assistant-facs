#!/usr/bin/env python3
"""
Main Application Entry Point

AI Wellness Assistant with FACS-based facial analysis.
Provides both CLI and programmatic interfaces for running the FACS analyzer.
"""

import sys
import os
import argparse
from pathlib import Path
import logging
from typing import Optional, Dict, Any

# Add src directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from facs_analyzer import FacsDetector, ActionUnitsAnalyzer, EmotionClassifier, WellnessAnalyzer


class WellnessAssistant:
    """
    Main application class that coordinates all components.
    
    Integrates facial detection, action unit analysis, emotion classification,
    and wellness metrics computation into a single interface.
    """
    
    def __init__(self):
        """Initialize the wellness assistant with all components."""
        self.logger = self._setup_logging()
        
        try:
            # Initialize all components
            self.detector = FacsDetector()
            self.au_analyzer = ActionUnitsAnalyzer()
            self.emotion_classifier = EmotionClassifier()
            self.wellness_analyzer = WellnessAnalyzer()
            
            self.logger.info("AI Wellness Assistant initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize AI Wellness Assistant: {str(e)}")
            raise
    
    def _setup_logging(self) -> logging.Logger:
        """Set up logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout)
            ]
        )
        return logging.getLogger('WellnessAssistant')
    
    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        """
        Perform complete FACS analysis on an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary containing all analysis results
        """
        try:
            self.logger.info(f"Analyzing image: {image_path}")
            
            # Check if file exists
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image file not found: {image_path}")
            
            # Step 1: Detect faces and extract landmarks
            landmarks = self.detector.detect_landmarks(image_path)
            if not landmarks:
                self.logger.warning("No faces detected in the image")
                return self._create_empty_result("No faces detected")
            
            # Step 2: Compute Action Units
            action_units = self.au_analyzer.compute_action_units(landmarks)
            
            # Step 3: Classify Emotion
            emotion_result = self.emotion_classifier.classify_emotion(action_units)
            
            # Step 4: Analyze Wellness
            wellness_metrics = self.wellness_analyzer.analyze_wellness(
                action_units,
                emotion_result.emotion,
                emotion_result.confidence
            )
            
            # Compile results
            result = {
                'image_path': image_path,
                'faces_detected': len(landmarks) if isinstance(landmarks, list) else 1,
                'action_units': action_units,
                'emotion': {
                    'primary_emotion': emotion_result.emotion,
                    'confidence': emotion_result.confidence,
                    'all_scores': emotion_result.all_scores,
                    'active_aus': emotion_result.active_aus
                },
                'wellness': wellness_metrics.to_dict(),
                'status': 'success'
            }
            
            self.logger.info(
                f"Analysis complete - Emotion: {emotion_result.emotion} "
                f"({emotion_result.confidence:.2f}), Wellness: {wellness_metrics.overall_wellness:.2f}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Analysis failed: {str(e)}")
            return self._create_error_result(str(e))
    
    def _create_empty_result(self, message: str) -> Dict[str, Any]:
        """Create an empty result dictionary."""
        return {
            'faces_detected': 0,
            'action_units': {},
            'emotion': {
                'primary_emotion': 'neutral',
                'confidence': 0.0,
                'all_scores': {},
                'active_aus': []
            },
            'wellness': {
                'stress_level': 0.0,
                'fatigue_level': 0.0,
                'mood_score': 0.0,
                'overall_wellness': 5.0,
                'confidence': 0.0
            },
            'status': 'no_face',
            'message': message
        }
    
    def _create_error_result(self, error_message: str) -> Dict[str, Any]:
        """Create an error result dictionary."""
        return {
            'status': 'error',
            'error': error_message,
            'faces_detected': 0,
            'action_units': {},
            'emotion': {'primary_emotion': 'unknown', 'confidence': 0.0},
            'wellness': {'overall_wellness': 0.0, 'confidence': 0.0}
        }
    
    def print_analysis_results(self, results: Dict[str, Any]):
        """Print analysis results in a formatted way."""
        print("\n" + "=" * 60)
        print("AI WELLNESS ASSISTANT - ANALYSIS RESULTS")
        print("=" * 60)
        
        if results['status'] == 'error':
            print(f"❌ Error: {results['error']}")
            return
        
        if results['status'] == 'no_face':
            print(f"⚠️  {results.get('message', 'No faces detected')}")
            return
        
        # Basic Info
        print(f"📁 Image: {results.get('image_path', 'N/A')}")
        print(f"👤 Faces Detected: {results['faces_detected']}")
        
        # Emotion Results
        emotion = results['emotion']
        print(f"\n😊 EMOTION ANALYSIS:")
        print(f"   Primary Emotion: {emotion['primary_emotion'].title()}")
        print(f"   Confidence: {emotion['confidence']:.1%}")
        
        if emotion['active_aus']:
            print(f"   Active Action Units: {', '.join(emotion['active_aus'])}")
        
        # Wellness Results
        wellness = results['wellness']
        print(f"\n🏥 WELLNESS METRICS:")
        print(f"   Overall Wellness: {wellness.get('overall_wellness', 0):.1f}/10")
        print(f"   Stress Level: {wellness.get('stress_level', 0):.1f}/10")
        print(f"   Fatigue Level: {wellness.get('fatigue_level', 0):.1f}/10")
        print(f"   Mood Score: {wellness.get('mood_score', 0):+.1f}/5")
        print(f"   Confidence: {wellness.get('confidence', 0):.1%}")
        
        # Action Units Summary
        action_units = results['action_units']
        if action_units:
            active_aus = {au: intensity for au, intensity in action_units.items() if intensity > 1.0}
            if active_aus:
                print(f"\n🎭 ACTIVE ACTION UNITS (>1.0):")
                for au, intensity in sorted(active_aus.items(), key=lambda x: x[1], reverse=True)[:5]:
                    print(f"   {au}: {intensity:.1f}")
        
        print("\n" + "=" * 60 + "\n")


def create_demo_script():
    """
    Create a simple demo script that can be run independently.
    """
    demo_content = '''
#!/usr/bin/env python3
"""Demo Script for AI Wellness Assistant"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main import WellnessAssistant

def run_demo():
    """Run a simple demo of the wellness assistant."""
    print("🤖 AI Wellness Assistant Demo")
    print("=" * 40)
    
    # Initialize the assistant
    try:
        assistant = WellnessAssistant()
        print("✅ Assistant initialized successfully!")
    except Exception as e:
        print(f"❌ Failed to initialize assistant: {e}")
        return
    
    # Demo message
    print("\n📝 Demo Notes:")
    print("• This is a FACS-based emotion recognition system")
    print("• It analyzes facial expressions for wellness metrics")
    print("• Requires MediaPipe and OpenCV for full functionality")
    print("• To analyze an image, use: python demo.py <image_path>")
    
    # Check if image path provided
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        print(f"\n🔍 Analyzing image: {image_path}")
        
        results = assistant.analyze_image(image_path)
        assistant.print_analysis_results(results)
    else:
        print("\n💡 To analyze an image, run: python demo.py path/to/image.jpg")
        print("\n📊 Component Status:")
        print(f"   FACS Detector: {'✅ Ready' if hasattr(assistant, 'detector') else '❌ Error'}")
        print(f"   Action Units: {'✅ Ready' if hasattr(assistant, 'au_analyzer') else '❌ Error'}")
        print(f"   Emotion Classifier: {'✅ Ready' if hasattr(assistant, 'emotion_classifier') else '❌ Error'}")
        print(f"   Wellness Analyzer: {'✅ Ready' if hasattr(assistant, 'wellness_analyzer') else '❌ Error'}")

if __name__ == "__main__":
    run_demo()
'''
    return demo_content


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="AI Wellness Assistant with FACS-based facial analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --analyze image.jpg          # Analyze a single image
  python main.py --create-demo               # Create demo script
        """
    )
    
    parser.add_argument(
        '--analyze', '-a',
        help='Analyze an image file'
    )
    
    parser.add_argument(
        '--create-demo',
        action='store_true',
        help='Create a demo script'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Handle create demo
    if args.create_demo:
        demo_path = 'demo.py'
        with open(demo_path, 'w') as f:
            f.write(create_demo_script())
        print(f"✅ Demo script created: {demo_path}")
        print(f"Run with: python {demo_path}")
        return
    
    # Handle image analysis
    if args.analyze:
        try:
            assistant = WellnessAssistant()
            results = assistant.analyze_image(args.analyze)
            assistant.print_analysis_results(results)
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            sys.exit(1)
        return
    
    # No arguments provided - show help
    parser.print_help()
    print("\n💡 Quick start: python main.py --create-demo")


if __name__ == "__main__":
    main()
