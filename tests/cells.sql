begin;
set local role fga_import;
do $$
declare doc jsonb; ls jsonb; one jsonb; v text:=repeat('a',40); h text:=repeat('b',64);
begin
  insert into fga_core.providers values('pitchapi',now(),'https://example.invalid');
  insert into fga_core.leagues select 'pitchapi',i::text,'XX','L' from generate_series(0,19) i;
  select jsonb_agg(jsonb_build_array(i::text,'XX','L') order by i) into ls from generate_series(0,19) i;
  one:='["test",0,"2025-12-01T21:00:00Z",["a","A"],["b","B"],0,1,"finished"]';
  doc:=jsonb_build_object('cell',0,'observed',now(),'leagues',ls,'games',jsonb_build_array(one),'flags',jsonb_build_array(0,0,0));
  perform fga_core.load_cell('example1','1',v,h,doc);
  perform fga_core.load_cell('example2','2',v,h,doc);
  if (select count(*) from fga_core.fixtures)<>1 or (select sum(matched) from fga_core.cells)<>1 then raise exception 'duplicate'; end if;
  begin
    perform fga_core.load_cell('example2','3',v,h,doc);
    raise exception 'replay accepted';
  exception when unique_violation then null; end;
  perform fga_core.load_cell('example3','3',v,h,jsonb_set(doc,'{games,0,5}','1'));
  if (select sum(corrections) from fga_core.cells)<>1 or (select btts from fga_core.fixtures) then raise exception 'correction'; end if;
  doc:=doc||jsonb_build_object('cell',47,'games','[["future",0,"2026-12-19T22:00:00Z",["a","A"],["b","B"],null,null,"not_started"]]'::jsonb);
  perform fga_core.load_cell('example4','4',v,h,doc);
  if (select count(*) from fga_core.schedule)<>1 or exists(select from fga_core.runs where status<>'ok') then raise exception 'future'; end if;
  begin
    perform fga_core.load_cell('example5','5',v,h,jsonb_set(doc,'{games,0,5}','0'));
    raise exception 'invalid accepted';
  exception when raise_exception then if sqlerrm<>'schedule' then raise; end if; end;
  if has_table_privilege('anon','fga_core.schedule','select') or has_table_privilege('authenticated','fga_core.cells','select') then raise exception 'grants';end if;
end $$;
rollback;
