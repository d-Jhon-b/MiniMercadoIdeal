import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import { CubeIcon } from '@heroicons/vue/24/outline'

import CheckoutSummary from '@/components/ui/Checkout/CheckoutSummary.vue'
import SummaryCard from '@/components/ui/Dashboard/SummaryCard.vue'
import BaseButton from '@/components/ui/Login/BaseButton.vue'
import type { CartItem } from '@/types/product'

describe('Liquid Glass UI Components', () => {
  it('renders SummaryCard title, value and emits click', async () => {
    const wrapper = mount(SummaryCard, {
      props: {
        title: 'Total de Produtos',
        value: 42,
        icon: CubeIcon,
      },
    })

    expect(wrapper.text()).toContain('Total de Produtos')
    expect(wrapper.text()).toContain('42')

    await wrapper.trigger('click')
    expect(wrapper.emitted('click')).toHaveLength(1)
  })

  it('disables BaseButton when loading is true', () => {
    const wrapper = mount(BaseButton, {
      props: { loading: true },
      slots: { default: 'Entrando...' },
    })

    const btn = wrapper.find('button')
    expect(btn.attributes('disabled')).toBeDefined()
    expect(wrapper.text()).toContain('Entrando...')
  })

  it('calculates total value correctly in CheckoutSummary', () => {
    const cart: CartItem[] = [
      {
        quantidade: 3,
        produto: {
          id: 1,
          nome: 'Suco Natural 1L',
          preco: 10.5,
          validade: '2026-12-30',
          quantidade_minima: 5,
          baixo_estoque: false,
          expirando_em_breve: false,
          estoque: { id: 1, categoria: 'Bebidas', quantidade: 20 },
        },
      },
    ]

    const wrapper = mount(CheckoutSummary, { props: { cart } })
    expect(wrapper.text()).toContain('R$ 31,50')
    expect(wrapper.text()).toContain('Suco Natural 1L')
  })
})
