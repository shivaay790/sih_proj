import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import CompanyCard from '../CompanyCard'

const baseCompany = {
  company_name: 'Asian Paints',
  sector: 'Manufacturing',
  industry: 'Paints & Coatings',
  internship_requirements: ['Java', 'Python', 'Data Analytics', 'Deep Learning'],
}

describe('CompanyCard naming', () => {
  it('reads the name from company_name', () => {
    render(<CompanyCard company={baseCompany} onApply={() => {}} />)
    expect(screen.getAllByText('Asian Paints').length).toBeGreaterThan(0)
  })

  it('reads the name from name when company_name is absent', () => {
    render(<CompanyCard company={{ name: 'Dell Technologies', sector: 'IT' }} onApply={() => {}} />)
    expect(screen.getAllByText('Dell Technologies').length).toBeGreaterThan(0)
  })

  it('prefers name over company_name when both exist', () => {
    render(<CompanyCard company={{ name: 'Preferred', company_name: 'Other', sector: 'IT' }} onApply={() => {}} />)
    expect(screen.getAllByText('Preferred').length).toBeGreaterThan(0)
    expect(screen.queryByText('Other')).toBeNull()
  })
})

describe('CompanyCard fallbacks', () => {
  it('falls back to Multiple Locations', () => {
    render(<CompanyCard company={baseCompany} onApply={() => {}} />)
    expect(screen.getByText('Multiple Locations')).toBeInTheDocument()
  })

  it('shows Various Skills when there are no requirements', () => {
    const { internship_requirements, ...noReqs } = baseCompany
    render(<CompanyCard company={noReqs} onApply={() => {}} />)
    expect(screen.getByText('Various Skills')).toBeInTheDocument()
  })

  it('shows N/A for missing founded and employees', () => {
    render(<CompanyCard company={baseCompany} onApply={() => {}} />)
    expect(screen.getByText(/Founded:\s*N\/A/)).toBeInTheDocument()
    expect(screen.getByText(/Employees:\s*N\/A/)).toBeInTheDocument()
  })
})

describe('CompanyCard requirements summary', () => {
  it('lists only the first two requirements and marks the rest', () => {
    render(<CompanyCard company={baseCompany} onApply={() => {}} />)
    expect(screen.getByText(/Java,\s*Python/)).toBeInTheDocument()
    expect(screen.getByText(/\+more/)).toBeInTheDocument()
  })

  it('omits the +more marker at exactly two requirements', () => {
    render(
      <CompanyCard
        company={{ ...baseCompany, internship_requirements: ['Java', 'Python'] }}
        onApply={() => {}}
      />
    )
    expect(screen.queryByText(/\+more/)).toBeNull()
  })
})

describe('CompanyCard interaction', () => {
  it('calls onApply once when the button is pressed', async () => {
    const onApply = vi.fn()
    render(<CompanyCard company={baseCompany} onApply={onApply} />)
    await userEvent.click(screen.getByRole('button'))
    expect(onApply).toHaveBeenCalledTimes(1)
  })
})

describe('CompanyCard resilience', () => {
  // Known defect: companyName is `company.name || company.company_name`, then
  // `companyName.includes('Ministry')` runs unguarded. A record carrying
  // neither key — which /companies can return — throws on render.
  it.fails('survives a company record with no name at all', () => {
    render(<CompanyCard company={{ sector: 'IT' }} onApply={() => {}} />)
  })
})
