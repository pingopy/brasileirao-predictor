import ast
import json
from datetime import datetime,timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest

PATH=Path(__file__).resolve().parents[2]/'collector'/'worker.py'


def load(namespace, *names):
    if not PATH.exists():pytest.skip('Executar no checkout completo: collector nao esta na imagem api')
    tree=ast.parse(PATH.read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(PATH),'exec'),namespace)
    return namespace


def environment(tmp_path,state):
    return {'ROOT':tmp_path,'PAUSE_FILE':tmp_path/'source-paused.json','read_state':Mock(return_value=state),
            'update':Mock(),'json':json,'datetime':datetime,'timezone':timezone}


def test_previous_failure_prevents_automatic_retry(tmp_path):
    ns=load(environment(tmp_path,{'status':'failed'}),'source_is_paused')
    assert ns['source_is_paused']()


def test_pause_marker_survives_success_state_and_is_not_overwritten(tmp_path):
    ns=load(environment(tmp_path,{'status':'success'}),'source_is_paused','pause_source')
    ns['pause_source']('fetch','RuntimeError')
    before=ns['PAUSE_FILE'].read_bytes()
    assert ns['source_is_paused']()
    ns['pause_source']('import','HTTPError',422)
    assert ns['PAUSE_FILE'].read_bytes()==before
    assert ns['update'].call_args.kwargs['status']=='blocked'


def test_fresh_state_is_not_marked_paused(tmp_path):
    ns=load(environment(tmp_path,{'status':'waiting'}),'source_is_paused')
    assert not ns['source_is_paused']()


def test_startup_after_failure_does_not_query_api_or_source(tmp_path):
    class Waiting(Exception):pass
    def wait():raise Waiting()
    ns=environment(tmp_path,{'status':'failed','phase':'fetch','error_type':'RuntimeError'})
    ns.update({'fcntl':SimpleNamespace(LOCK_EX=2,LOCK_NB=4,flock=Mock()),
               'HTTPServer':Mock(return_value=SimpleNamespace(serve_forever=Mock())), 'Handler':object,
               'threading':SimpleNamespace(Thread=Mock(return_value=SimpleNamespace(start=Mock())),Event=lambda:SimpleNamespace(wait=wait)),
               'get':Mock(),'collect':Mock()})
    load(ns,'source_is_paused','pause_source','main')
    with pytest.raises(Waiting):ns['main']()
    ns['get'].assert_not_called();ns['collect'].assert_not_called()
