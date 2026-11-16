"""Out-of-order concurrent transport cannot resurrect an older game dialogue."""
from concurrent.futures import ThreadPoolExecutor
import random
import unittest
from crps.lan import EventBus
from crps.contracts import TvEvent

class EventBusBurstTests(unittest.TestCase):
    def test_thousand_concurrent_show_and_clear_callbacks_never_rewind(self):
        bus=EventBus()
        bus.reset_session('engine-original')
        generated=[]
        for number in range(1,1001):
            kind='clear' if number % 7 == 0 else 'show'
            generated.append(TvEvent(number,'engine-original',kind,
                                     'Türkçe '+str(number) if kind=='show' else '',
                                     source_seq=number))
        rng=random.Random(408)
        rng.shuffle(generated)
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(bus.send,generated))
        current=bus.poll(0,timeout_s=.01,client_session=bus.session)
        self.assertEqual(current['type'],'event')
        self.assertEqual(current['event']['text'],'Türkçe 1000')
        self.assertEqual(current['event']['source_seq'],1000)
        # An old-generation callback must not affect this new generation.
        bus.reset_session('engine-new')
        bus.send(TvEvent(2000,'engine-original','show','YANLIŞ',2000))
        bus.send(TvEvent(1,'engine-new','show','Güncel!',1))
        result=bus.poll(0,timeout_s=.01,client_session=bus.session)
        self.assertEqual(result['event']['text'],'Güncel!')

if __name__=='__main__':unittest.main()
