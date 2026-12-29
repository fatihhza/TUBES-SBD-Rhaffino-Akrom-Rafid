import os
import zlib
from xml.dom import minidom
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rencana.jmx")
DATA = "${__P(datadir,data)}"


def prop(kind, name, value):
    return f'<{kind}Prop name="{name}">{escape(str(value))}</{kind}Prop>'


def sprop(name, value):
    return f'<stringProp name="{name}">{escape(str(value))}</stringProp>'


def bprop(name, value):
    return f'<boolProp name="{name}">{str(value).lower()}</boolProp>'


def tree(node, children=""):
    return f"{node}\n<hashTree>\n{children}</hashTree>\n"


def csv(name, filename, variables, recycle=True):
    return tree(f'''<CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="{name}" enabled="true">
{sprop("delimiter", ",")}{sprop("fileEncoding", "UTF-8")}{sprop("filename", f"{DATA}/{filename}")}
{bprop("ignoreFirstLine", False)}{bprop("quotedData", False)}{bprop("recycle", recycle)}
{sprop("shareMode", "shareMode.all")}{bprop("stopThread", False)}{sprop("variableNames", variables)}
</CSVDataSet>''')


def headers(with_auth):
    h = [("Content-Type", "application/json"), ("Accept", "application/json")]
    if with_auth:
        h.append(("Authorization", "Bearer ${token}"))
    items = "".join(
        f'<elementProp name="" elementType="Header">{sprop("Header.name", k)}{sprop("Header.value", v)}</elementProp>'
        for k, v in h)
    return tree(f'<HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="HTTP Header Manager" enabled="true">'
                f'<collectionProp name="HeaderManager.headers">{items}</collectionProp></HeaderManager>')


def assertion_code(code):
    return tree(f'''<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Kode respons = {code}" enabled="true">
<collectionProp name="Asserion.test_strings">{sprop(str(zlib.crc32(code.encode())), code)}</collectionProp>
{sprop("Assertion.custom_message", "")}{sprop("Assertion.test_field", "Assertion.response_code")}
{bprop("Assertion.assume_success", False)}<intProp name="Assertion.test_type">8</intProp>
</ResponseAssertion>''')


def assertion_body(text):
    return tree(f'''<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Isi respons memuat {escape(text, {chr(34): '&quot;'})}" enabled="true">
<collectionProp name="Asserion.test_strings">{sprop(str(zlib.crc32(text.encode())), text)}</collectionProp>
{sprop("Assertion.custom_message", "")}{sprop("Assertion.test_field", "Assertion.response_data")}
{bprop("Assertion.assume_success", False)}<intProp name="Assertion.test_type">2</intProp>
</ResponseAssertion>''')


def extractor():
    return tree(f'''<JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Ambil token JWT" enabled="true">
{sprop("JSONPostProcessor.referenceNames", "token")}{sprop("JSONPostProcessor.jsonPathExprs", "$.token")}
{sprop("JSONPostProcessor.match_numbers", "1")}{sprop("JSONPostProcessor.defaultValues", "NOT_FOUND")}
</JSONPostProcessor>''')


def sampler(name, method, path, params=None, body=None, checks=""):
    if body is not None:
        args = (f'<elementProp name="HTTPsampler.Arguments" elementType="Arguments"><collectionProp name="Arguments.arguments">'
                f'<elementProp name="" elementType="HTTPArgument">{bprop("HTTPArgument.always_encode", False)}'
                f'{sprop("Argument.value", body)}{sprop("Argument.metadata", "=")}</elementProp></collectionProp></elementProp>')
        raw = bprop("HTTPSampler.postBodyRaw", True)
    else:
        items = "".join(
            f'<elementProp name="{k}" elementType="HTTPArgument">{bprop("HTTPArgument.always_encode", True)}'
            f'{sprop("Argument.value", v)}{sprop("Argument.metadata", "=")}{bprop("HTTPArgument.use_equals", True)}'
            f'{sprop("Argument.name", k)}</elementProp>' for k, v in (params or []))
        args = f'<elementProp name="HTTPsampler.Arguments" elementType="Arguments"><collectionProp name="Arguments.arguments">{items}</collectionProp></elementProp>'
        raw = ""
    node = f'''<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{escape(name)}" enabled="true">
{raw}{args}{sprop("HTTPSampler.path", path)}{sprop("HTTPSampler.method", method)}
{bprop("HTTPSampler.follow_redirects", True)}{bprop("HTTPSampler.auto_redirects", False)}
{bprop("HTTPSampler.use_keepalive", True)}{bprop("HTTPSampler.DO_MULTIPART_POST", False)}
</HTTPSamplerProxy>'''
    return tree(node, checks)


def timer():
    return tree('''<UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think time 500-1500 ms" enabled="true">
<stringProp name="ConstantTimer.delay">500</stringProp><stringProp name="RandomTimer.range">1000</stringProp>
</UniformRandomTimer>''')


def thread_group(name, var, inner):
    return tree(f'''<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="{name}" enabled="true">
{sprop("ThreadGroup.on_sample_error", "continue")}
<elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller" enabled="true">
{bprop("LoopController.continue_forever", False)}<intProp name="LoopController.loops">-1</intProp></elementProp>
{sprop("ThreadGroup.num_threads", "${__P(" + var + ",5)}")}{sprop("ThreadGroup.ramp_time", "${__P(ramp,10)}")}
{bprop("ThreadGroup.scheduler", True)}{sprop("ThreadGroup.duration", "${__P(duration,120)}")}{sprop("ThreadGroup.delay", "")}
{bprop("ThreadGroup.same_user_on_next_iteration", True)}
</ThreadGroup>''', inner)


LOGIN_BODY = '{"username":"${username}","password":"${password}"}'
login_checks = assertion_code("200") + assertion_body('"token"')


def login_sampler(name):
    return sampler(name, "POST", "/api/login", body=LOGIN_BODY, checks=login_checks + extractor())


def once_login(csv_file):
    return csv("CSV akun", csv_file, "username,password") + tree(
        '<OnceOnlyController guiclass="OnceOnlyControllerGui" testclass="OnceOnlyController" testname="Login sekali per thread" enabled="true"/>',
        login_sampler("Login (setup, tidak dihitung sebagai skenario)"))


def build():
    ok = assertion_code("200") + assertion_body('"data"')
    g_login = thread_group("1. Login", "threads_login",
                           csv("CSV akun login", "users_login.csv", "username,password") + headers(False)
                           + login_sampler("POST /api/login") + timer())
    random_cari = tree(
        '<RandomController guiclass="RandomControlGui" testclass="RandomController" testname="Pilih satu pencarian" enabled="true"><intProp name="InterleaveControl.style">1</intProp></RandomController>',
        sampler("GET /api/reservasi (paginasi cursor + status)", "GET", "/api/reservasi",
                [("limit", "20"), ("cursor", "${cursor}"), ("status", "${status}")], checks=ok)
        + sampler("GET /api/reservasi (riwayat tamu)", "GET", "/api/reservasi",
                  [("limit", "20"), ("id_tamu", "${id_tamu}")], checks=ok)
        + sampler("GET /api/tamu (nama + alamat)", "GET", "/api/tamu",
                  [("limit", "20"), ("nama", "${nama}"), ("alamat", "${alamat}")], checks=ok))
    g_cari = thread_group("2. Pencarian dan filter tabel besar", "threads_cari",
                          once_login("users_rsp.csv") + csv("CSV pencarian", "cari.csv", "cursor,status,id_tamu,nama,alamat")
                          + headers(True) + random_cari + timer())
    g_lap = thread_group("3. Laporan agregasi", "threads_laporan",
                         once_login("users_mgr.csv") + csv("CSV laporan", "laporan.csv", "tahun,metode") + headers(True)
                         + sampler("GET /api/laporan/pendapatan", "GET", "/api/laporan/pendapatan",
                                   [("tahun", "${tahun}"), ("metode", "${metode}")], checks=ok) + timer())
    tulis_body = ('{"id_tamu":${id_tamu},"id_kamar":${id_kamar},"tanggal_checkin":"${checkin}",'
                  '"tanggal_checkout":"${checkout}","metode_pembayaran":"${metode}"}')
    g_tulis = thread_group("4. Tulis (reservasi + pembayaran)", "threads_tulis",
                           once_login("users_rsp.csv") + csv("CSV tulis (baris unik)", "tulis.csv", "id_tamu,id_kamar,checkin,checkout,metode", recycle=False)
                           + headers(True)
                           + sampler("POST /api/reservasi", "POST", "/api/reservasi", body=tulis_body,
                                     checks=assertion_code("201") + assertion_body('"id_reservasi"')) + timer())
    defaults = tree('''<ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" testname="HTTP Request Defaults" enabled="true">
<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true"><collectionProp name="Arguments.arguments"/></elementProp>
<stringProp name="HTTPSampler.domain">${__P(host,127.0.0.1)}</stringProp><stringProp name="HTTPSampler.port">${__P(port,3000)}</stringProp>
<stringProp name="HTTPSampler.protocol">http</stringProp><stringProp name="HTTPSampler.contentEncoding">UTF-8</stringProp>
<stringProp name="HTTPSampler.path"></stringProp><stringProp name="HTTPSampler.connect_timeout">5000</stringProp>
<stringProp name="HTTPSampler.response_timeout">30000</stringProp>
</ConfigTestElement>''')
    plan = tree('''<TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="Stress Test Sistem Reservasi Hotel" enabled="true">
<boolProp name="TestPlan.functional_mode">false</boolProp><boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
<elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true"><collectionProp name="Arguments.arguments"/></elementProp>
</TestPlan>''', defaults + g_login + g_cari + g_lap + g_tulis)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">\n'
            f'<hashTree>\n{plan}</hashTree>\n</jmeterTestPlan>\n')


if __name__ == "__main__":
    xml = build()
    minidom.parseString(xml.encode("utf-8"))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(xml)
    print("rencana.jmx ditulis:", OUT, len(xml), "byte")
