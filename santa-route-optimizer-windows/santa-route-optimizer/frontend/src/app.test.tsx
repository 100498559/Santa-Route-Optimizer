// @vitest-environment jsdom
import {render,screen,fireEvent,cleanup} from '@testing-library/react'
import {afterEach,expect,test,vi} from 'vitest'
import App from './App'
vi.mock('./MapView',()=>({default:()=>null}))
afterEach(cleanup)
const cities=[{capital:'Paris',country:'France',iso:'FR',continent:'Europe',lat:49,lon:2},{capital:'Tokyo',country:'Japan',iso:'JP',continent:'Asia',lat:36,lon:140}]
vi.stubGlobal('fetch',vi.fn(async(u:string)=>({ok:true,json:async()=>cities,text:async()=>'def nearest():'+u})))
test('continent filter updates the count',async()=>{
  const {container}=render(<App/>); await screen.findByText(/Paris/)
  const count=()=>container.querySelector('.stats b')!.textContent
  expect(count()).toBe('2')
  fireEvent.change(container.querySelector('#cont')!,{target:{value:'Asia'}})
  expect(count()).toBe('1')
})
test('lessons show source code',async()=>{
  render(<App/>); fireEvent.click(screen.getByText('Learn the algorithm')); fireEvent.click(screen.getByText('2opt'))
  expect(await screen.findByText(/source\/2opt/)).toBeTruthy()
})
