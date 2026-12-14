"""State-machine checks complement, rather than replace, physical trials."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from supervised_bridge import ReviewSupervisor

class RecoveryInterlocks(unittest.TestCase):
    def test_pause_resume_requires_new_review_consent(self):
        s=ReviewSupervisor();s.authorize('test',1);s.pause(2);s.review_pending=True
        s.resume(3);s.authorize('initial_A_does_not_authorize_recovery',4)
        self.assertEqual(s.state,'PAUSED')
        s.review_pending=False;s.resume(5)
        self.assertEqual(s.state,'RUNNING')

    def test_stop_remains_terminal_from_review(self):
        s=ReviewSupervisor();s.authorize('test',1);s.pause(2);s.review_pending=True
        s.stop('operator_stop',3);s.review_pending=False
        s.resume(4);s.authorize('new_A',5);s.transition('RUNNING','attempted_restart',6)
        self.assertEqual(s.state,'STOPPED');self.assertEqual(s.reason,'operator_stop')

if __name__=='__main__':unittest.main()
