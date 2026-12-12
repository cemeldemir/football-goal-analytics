begin;
set local role fga_import;
do $$
declare
  doc jsonb;
  args text:=repeat('a',40);
  h text:=repeat('b',64);
begin
  select jsonb_build_object('observed',now(),
    'leagues',(select jsonb_agg(jsonb_build_array(i,'XX','test','2026')) from generate_series(1,20) i),
    'games',(select jsonb_agg(jsonb_build_array(i,i%20,case when i<=19 then '2026-12-11T00:00Z' else '2026-12-05T00:00Z' end,
       jsonb_build_array('a','A'),jsonb_build_array('b','B'),i%2,1,'finished') order by i)
       from generate_series(1,191) i)) into doc;
  begin
    perform fga_core.insert_week('invalid0','1',args,h,jsonb_set(doc,'{games,190,2}','"2026-12-12T00:00Z"'));
    raise exception 'accepted boundary';
  exception when raise_exception then if sqlerrm<>'outside window' then raise; end if; end;
  if exists(select from fga_core.receipts) or exists(select from fga_core.fixtures) then raise exception 'partial'; end if;
  perform fga_core.insert_week('original','1',args,h,doc);
  begin
    perform fga_core.insert_week('original','1',args,h,doc);
    raise exception 'replay';
  exception when unique_violation then null; end;
  perform fga_core.insert_week('newtoken','2',args,h,doc);
  if (select count(*) from fga_core.fixtures)<>191 or
     (select count(*) from fga_core.fixtures where btts)<>96 then raise exception 'duplicate or label'; end if;
  begin
    perform fga_core.insert_week('conflict','3',args,h,jsonb_set(doc,'{games,0,5}','2'));
    raise exception 'accepted conflict';
  exception when raise_exception then if sqlerrm<>'fixture conflict' then raise; end if; end;
  if has_table_privilege(current_user,'fga_core.fixtures','UPDATE,DELETE') or
     has_table_privilege(current_user,'fga_core.stats','INSERT') or
     has_function_privilege('anon','fga_core.insert_week(text,text,text,text,jsonb)','EXECUTE') then raise exception 'scope'; end if;
end $$;
rollback;
