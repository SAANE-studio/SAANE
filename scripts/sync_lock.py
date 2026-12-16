"""Nonblocking cross-process commit lock, separate from the preview lifetime lock."""
import os


class SyncLock:
    def __init__(self, directory):
        directory.mkdir(parents=True,exist_ok=True)
        self.path=directory/'sync.lock'

    def __enter__(self):
        self.file=self.path.open('a+b')
        if self.file.seek(0,2)==0:self.file.write(b'0');self.file.flush()
        self.file.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(self.file.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as error:
            self.file.close()
            raise ValueError('Sync already running; retry after the current commit') from error
        return self

    def __exit__(self,*args):
        if os.name=='nt':
            import msvcrt
            self.file.seek(0);msvcrt.locking(self.file.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            fcntl.flock(self.file.fileno(),fcntl.LOCK_UN)
        self.file.close()
