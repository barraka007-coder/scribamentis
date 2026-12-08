import pytest
from scriba.external_xml import read_lines


def write(tmp_path,text):
    path=tmp_path/'page.xml';path.write_text(text,encoding='utf-8');return path


def test_page_preserves_historical_glyphs_and_polygon(tmp_path):
    path=write(tmp_path,'<PcGts xmlns="urn:test"><Page imageFilename="page.jpg" imageWidth="100" imageHeight="80"><TextLine id="l1"><Coords points="2,3 30,3 30,20 2,20"/><TextEquiv index="0"><Unicode>ſ ſſ ä. </Unicode></TextEquiv></TextLine></Page></PcGts>')
    result=read_lines(path);row=result['lines'][0]
    assert row['literal_text']=='ſ ſſ ä. 'and row['box']==[2,3,31,21]
    assert result['image_size']==[100,80]


def test_alto_full_line_string_not_retokenized(tmp_path):
    path=write(tmp_path,'<alto><Description><sourceImageInformation><fileName>page.jpg</fileName></sourceImageInformation></Description><Layout><Page WIDTH="100" HEIGHT="80"><TextLine ID="l" HPOS="1" VPOS="2" WIDTH="90" HEIGHT="20"><String CONTENT="Woboržicze  2."/></TextLine></Page></Layout></alto>')
    assert read_lines(path)['lines'][0]['literal_text']=='Woboržicze  2.'


def test_alto_explicit_spaces_and_hyphen_preserved(tmp_path):
    path=write(tmp_path,'<alto><Description><sourceImageInformation><fileName>page.jpg</fileName></sourceImageInformation></Description><Layout><Page WIDTH="100" HEIGHT="80"><TextLine ID="l" HPOS="1" VPOS="2" WIDTH="90" HEIGHT="20"><String CONTENT="Chur"/><SP/><String CONTENT="Fürſt"/><HYP CONTENT="="/></TextLine></Page></Layout></alto>')
    assert read_lines(path)['lines'][0]['literal_text']=='Chur Fürſt='


@pytest.mark.parametrize('bad',[('2,3 110,3 110,20','page.jpg'),('2,3 nan,3 30,20','page.jpg'),('2,3 30,3 30,20','../page.jpg')])
def test_unsafe_image_or_geometry_rejected(tmp_path,bad):
    points,filename=bad;path=write(tmp_path,f'<PcGts><Page imageFilename="{filename}" imageWidth="100" imageHeight="80"><TextLine id="l"><Coords points="{points}"/><TextEquiv><Unicode>text</Unicode></TextEquiv></TextLine></Page></PcGts>')
    with pytest.raises(ValueError):read_lines(path)


def test_ambiguous_alternative_indices_not_silently_selected(tmp_path):
    path=write(tmp_path,'<PcGts><Page imageFilename="page.jpg" imageWidth="100" imageHeight="80"><TextLine id="l"><Coords points="2,3 30,3 30,20"/><TextEquiv><Unicode>first</Unicode></TextEquiv><TextEquiv><Unicode>second</Unicode></TextEquiv></TextLine></Page></PcGts>')
    with pytest.raises(ValueError,match='Ambiguous'):read_lines(path)


def test_actual_decoded_dimensions_bound_unscaled_coordinates_explicitly(tmp_path):
    path=write(tmp_path,'<PcGts><Page imageFilename="page.tif" imageWidth="50" imageHeight="40"><TextLine id="l"><Coords points="20,10 80,10 80,60 20,60"/><TextEquiv><Unicode>ſcript</Unicode></TextEquiv></TextLine></Page></PcGts>')
    with pytest.raises(ValueError,match='exceeds'):read_lines(path)
    result=read_lines(path,actual_image_size=(100,80))
    assert result['declared_image_size']==[50,40]and result['image_size']==[100,80]
    assert result['geometry_bounds_source']=='actual_decoded_image'
    assert result['lines'][0]['box']==[20,10,81,61]
    assert result['lines'][0]['literal_text']=='ſcript'
    with pytest.raises(ValueError,match='exceeds'):read_lines(path,actual_image_size=(70,55))


@pytest.mark.parametrize('bad',[(0,80),(100.5,80),(True,80),(100,)])
def test_actual_dimension_override_requires_positive_integer_pair(tmp_path,bad):
    path=write(tmp_path,'<PcGts><Page imageFilename="p.tif" imageWidth="100" imageHeight="80"/></PcGts>')
    with pytest.raises(ValueError,match='actual decoded'):read_lines(path,actual_image_size=bad)
