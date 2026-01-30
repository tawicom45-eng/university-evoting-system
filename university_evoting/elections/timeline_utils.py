"""
Timeline utilities for automatic election results posting.
Integrates with the timeline module to auto-post results when voting ends.
"""

from django.utils import timezone
from django.db.models import Q
from .models import Election


def auto_post_results_on_timeline_completion():
    """
    Automatically post results for elections where voting has ended.
    This function should be called periodically (e.g., via celery beat) or
    when the timeline transitions to the results phase.
    
    Returns:
        dict: Statistics about posted results
    """
    try:
        # Find all published elections where:
        # 1. Voting period has ended
        # 2. Results have not yet been posted
        elections_to_post = Election.objects.filter(
            is_published=True,
            end_time__lt=timezone.now(),
            results_posted=False
        )
        
        posted_count = 0
        failed_elections = []
        
        for election in elections_to_post:
            try:
                election.post_results()
                posted_count += 1
                print(f"✓ Results posted for: {election.name}")
            except Exception as e:
                failed_elections.append({
                    'election_id': election.id,
                    'election_name': election.name,
                    'error': str(e)
                })
                print(f"✗ Failed to post results for {election.name}: {e}")
        
        return {
            'success': True,
            'total_processed': elections_to_post.count(),
            'posted_count': posted_count,
            'failed_count': len(failed_elections),
            'failed_elections': failed_elections
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'posted_count': 0
        }


def get_election_timeline_status(election_id=None):
    """
    Get the current timeline status for an election or all elections.
    Useful for determining if results should be posted.
    
    Args:
        election_id (int, optional): Specific election ID to check
    
    Returns:
        dict: Timeline status information
    """
    try:
        if election_id:
            elections = Election.objects.filter(id=election_id)
        else:
            elections = Election.objects.filter(is_published=True)
        
        timeline_data = {
            'current_time': timezone.now().isoformat(),
            'elections': []
        }
        
        for election in elections:
            now = timezone.now()
            status = 'pending'
            
            if now < election.start_time:
                status = 'pending'
            elif now >= election.start_time and now < election.end_time:
                status = 'active'
            elif now >= election.end_time:
                if election.results_posted:
                    status = 'results_posted'
                else:
                    status = 'ended_results_pending'
            
            timeline_data['elections'].append({
                'id': election.id,
                'name': election.name,
                'status': status,
                'start_time': election.start_time.isoformat(),
                'end_time': election.end_time.isoformat(),
                'results_posted': election.results_posted,
                'results_posted_at': election.results_posted_at.isoformat() if election.results_posted_at else None,
                'time_until_end': str(election.end_time - now) if now < election.end_time else 'Ended',
            })
        
        return timeline_data
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def schedule_results_posting(election_id):
    """
    Schedule automatic results posting for a specific election.
    Can be integrated with task queues like Celery.
    
    Args:
        election_id (int): Election ID to schedule
    
    Returns:
        dict: Scheduling status
    """
    try:
        election = Election.objects.get(id=election_id)
        
        # Calculate delay until voting ends
        now = timezone.now()
        end_time = election.end_time
        
        if now >= end_time:
            # Voting already ended, post immediately
            election.post_results()
            return {
                'success': True,
                'message': f'Results posted immediately for {election.name}',
                'results_posted': True
            }
        else:
            # Schedule for posting at the end time
            delay_seconds = int((end_time - now).total_seconds())
            
            # This is a placeholder - in production, integrate with Celery or similar
            # Example: task.apply_async((election_id,), countdown=delay_seconds)
            
            return {
                'success': True,
                'message': f'Results posting scheduled for {election.name}',
                'scheduled_for': end_time.isoformat(),
                'delay_seconds': delay_seconds
            }
    
    except Election.DoesNotExist:
        return {
            'success': False,
            'error': f'Election with ID {election_id} not found'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
